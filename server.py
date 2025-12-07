"""
SmartWaste - Central Server
Waste management system
This server handles TCP connections from waste bin sensors & collection agents
"""

import asyncio
import json
import socket
from datetime import datetime
from multiprocessing import Process, Queue, Manager
import math
import logging

# server logging config
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('SmartWaste-Server')

# network config
TCP_HOST = '127.0.0.1'
TCP_PORT = 5000
UDP_PORT = 5001
# min waste bin fill level to consider for collecting
FILL_THRESHOLD = 70


class SmartWasteServer:
    def __init__(self):
        self.manager = Manager()
        self.bins_data = self.manager.dict()  # shared data for bins
        self.route_queue = Queue()  # route queue for collector
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.clients = []
        
    # handle incoming TCP client connections (sensors/collectors)
    async def handle_client(self, reader, writer):
        addr = writer.get_extra_info('peername')
        logger.info(f"New connection from {addr}")
        
        try:
            while True:
                data = await reader.read(1024)
                if not data:
                    break
                
                try:
                    message = json.loads(data.decode()) # from bytes to string to object
                    await self.process_message(message, writer, addr)
                except json.JSONDecodeError:
                    logger.error(f"Invalid msg from {addr}")
                    
        except asyncio.CancelledError:
            pass #to handle server shutdown & cancel all running tasks
        except Exception as e:
            logger.error(f"Error from {addr}: {e}")
        finally:
            logger.info(f"{addr} disconnected")
            writer.close()
            await writer.wait_closed()
    
    # process incoming msgs
    async def process_message(self, message, writer, addr):
        msg_type = message.get('type')
        
        if msg_type == 'sensor_data':

            bin_id = message['bin_id']
            fill_level = message['fill_level']
            location = message['location']
            timestamp = message['timestamp']
            
            self.bins_data[bin_id] = {
                'fill_level': fill_level,
                'location': location,
                'timestamp': timestamp,
                'addr': addr
            }
            
            logger.info(f"Waste bin {bin_id}: {fill_level}% filled at {location}")
            
            # if fill lvl > 80%  send UDP alert to collectors
            if fill_level > 80:
                await self.send_udp_alert(bin_id, fill_level, location)
            
            # send ack to sensor
            response = {
                'status': 'ok',
                'message': 'Data received',
            }
            writer.write(json.dumps(response).encode()) # adds bytes to buffer
            await writer.drain() # wait till buffer bytes are sent
            
        elif msg_type == 'request_route':
            logger.info(f"Agent {addr} is requesting route")
            
            if addr not in self.clients:
                self.clients.append(addr)
            
            calc_process = Process(
                target=self.calculate_route_in_process,
                args=(self)
            )
            calc_process.start()
            loop = asyncio.get_event_loop()

            def get_route_from_queue():
                return self.route_queue.get(timeout=10) # 10 secs of timeout
            
            try:
                # wait for route calculation in separate process without blocking event loop
                route = await loop.run_in_executor(None, get_route_from_queue)
                logger.info("Route successfully retrieved from process queue.")
            except Exception as e:
                logger.error(f"Error getting route from queue or timeout: {e}")
                route = []

            calc_process.join() # ensure calc process ends

            response = {
                'type': 'route_response',
                'route': route,
                'timestamp': datetime.now().isoformat()
            }
            
            writer.write(json.dumps(response).encode())
            await writer.drain()
            
        elif msg_type == 'get_status':
            logger.info(f"Status request from {addr}")
            status = self.get_system_status()
            writer.write(json.dumps(status).encode())
            await writer.drain()
    
    async def send_udp_alert(self, bin_id, fill_level, location):
        alert = {
            'type': 'alert',
            'bin_id': bin_id,
            'fill_level': fill_level,
            'location': location,
            'message': f'ALERT: Trash bin {bin_id} is at {fill_level}%',
            'timestamp': datetime.now().isoformat()
        }
        
        # broadcast UDP alert to all collectors
        message = json.dumps(alert).encode()
        self.udp_socket.sendto(message, ('127.0.0.1', UDP_PORT))
        logger.warning(f"UDP alert for {bin_id}")
    
    def calculate_route_sync(self):
        # Filter trash bin to collect
        bins_to_collect = []
        for bin_id, data in self.bins_data.items():
            if data['fill_level'] >= FILL_THRESHOLD:
                bins_to_collect.append({
                    'bin_id': bin_id,
                    'fill_level': data['fill_level'],
                    'location': data['location']
                })
        
        # sort by fill lvl descending 
        bins_to_collect.sort(key=lambda x: x['fill_level'], reverse=True)
        
        #  NN algorithm to calculate route
        if not bins_to_collect:
            return []
        
        route = []
        current_location = {'lat': 36.8065, 'lon': 10.1815}  # start point by default Tunis city center
        remaining = bins_to_collect.copy()
        
        while remaining:
            # find nearest trash bin
            nearest = min(remaining, key=lambda b: SmartWasteServer.calculate_distance(current_location, b['location']))
            route.append(nearest)
            current_location = nearest['location']
            remaining.remove(nearest)
        
        logger.info(f"Route calculated : {len(route)} trash bins to collect")
        self.route_queue.put(route)
    
    @staticmethod
    def calculate_distance(loc1, loc2):
        R = 6371.0 # earth's radius in km

        # convert degrees to radians
        lat1_rad = math.radians(loc1['lat'])
        lon1_rad = math.radians(loc1['lon'])
        lat2_rad = math.radians(loc2['lat'])
        lon2_rad = math.radians(loc2['lon'])

        # difference in coordinates
        dlon = lon2_rad - lon1_rad
        dlat = lat2_rad - lat1_rad

        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2     #Haversine formula
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))  # central angle formula

        distance = R * c # distance in km

        return distance
    
    def get_system_status(self):
        total_bins = len(self.bins_data)
        critical_bins = sum(1 for data in self.bins_data.values() if data['fill_level'] > 80)
        full_bins = sum(1 for data in self.bins_data.values() if data['fill_level'] >= FILL_THRESHOLD)
        
        return {
            'type': 'status',
            'total_bins': total_bins,
            'critical_bins': critical_bins,
            'bins_to_collect': full_bins,
            'timestamp': datetime.now().isoformat()
        }
    
    async def start(self):
        server = await asyncio.start_server(
            self.handle_client, TCP_HOST, TCP_PORT
        )
        
        addr = server.sockets[0].getsockname()
        logger.info(f"TCP server started on {addr}")
        logger.info(f"Alerts udp port: {UDP_PORT}")
        logger.info("waiting for connections...")
        
        async with server:
            await server.serve_forever()


def main():
    server = SmartWasteServer()
    try:
        asyncio.run(server.start())
    except KeyboardInterrupt:
        logger.info("server stopped...")


if __name__ == '__main__':
    main()