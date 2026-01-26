# hand_processor.py - SAVE AS Text DAT named "hand_processor"

import socket
import time
from collections import deque
import random

# Global instance
_processor = None

class HandProcessor:
    def __init__(self):
        print("=" * 60)
        print("HAND PROCESSOR STARTED")
        print("=" * 60)
        
        # OSC setup
        self.osc_target = ('192.168.42.21', 7773)
        try:
            self.osc_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.osc_socket.settimeout(0.01)
        except:
            self.osc_socket = None
        
        # State
        self.frame = 0
        self.positions = {
            'l': {'x': 640.0, 'y': 360.0, 'active': False, 'fade': 0.0},
            'r': {'x': 640.0, 'y': 360.0, 'active': False, 'fade': 0.0}
        }
        
        # History for smoothing
        self.history = {
            'l': {'x': deque(maxlen=5), 'y': deque(maxlen=5)},
            'r': {'x': deque(maxlen=5), 'y': deque(maxlen=5)}
        }
        
        # Detection buffer
        self.detection_buf = {
            'l': deque([False] * 5, maxlen=5),
            'r': deque([False] * 5, maxlen=5)
        }
    
    def read_hand(self, hand):
        """Read from oakselect_joints"""
        try:
            oak = op('oakselect_joints')
            if not oak:
                return 0, 0, 0
            
            x_chan = oak[f'hand_{hand}:tx']
            y_chan = oak[f'hand_{hand}:ty']
            d_chan = oak[f'hand_{hand}:detected']
            
            if not x_chan or not y_chan or not d_chan:
                return 0, 0, 0
            
            x = float(x_chan.vals[0]) if x_chan.vals else 0
            y = float(y_chan.vals[0]) if y_chan.vals else 0
            detected = float(d_chan.vals[0]) if d_chan.vals else 0
            
            return x, y, detected
            
        except:
            return 0, 0, 0
    
    def send_osc(self, address, value):
        """Send OSC message"""
        if self.osc_socket:
            try:
                msg = f"{address} {value}".encode('ascii')
                self.osc_socket.sendto(msg, self.osc_target)
            except:
                pass
    
    def smooth_position(self, hand, x, y):
        """Apply smoothing"""
        self.history[hand]['x'].append(x)
        self.history[hand]['y'].append(y)
        
        if len(self.history[hand]['x']) < 2:
            return x, y
        
        # Average of history
        avg_x = sum(self.history[hand]['x']) / len(self.history[hand]['x'])
        avg_y = sum(self.history[hand]['y']) / len(self.history[hand]['y'])
        
        # Blend with current (70% history, 30% current)
        smooth_x = avg_x * 0.7 + x * 0.3
        smooth_y = avg_y * 0.7 + y * 0.3
        
        return smooth_x, smooth_y
    
    def update_detection(self, hand, is_valid):
        """Update detection with hysteresis"""
        self.detection_buf[hand].append(is_valid)
        
        true_count = sum(1 for v in self.detection_buf[hand] if v)
        
        if self.positions[hand]['active']:
            # Need 2/5 to stay active
            self.positions[hand]['active'] = (true_count >= 2)
        else:
            # Need 4/5 to become active
            self.positions[hand]['active'] = (true_count >= 4)
        
        return self.positions[hand]['active']
    
    def apply_fade(self, hand):
        """Apply ink-fade effect"""
        if self.positions[hand]['fade'] >= 1.0:
            return 640.0, 360.0  # Center screen
        
        # Increase fade
        self.positions[hand]['fade'] = min(1.0, self.positions[hand]['fade'] + 0.02)
        
        current = self.positions[hand]
        
        # Add organic movement
        fade_x = current['x'] + random.uniform(-20, 20) * current['fade']
        fade_y = current['y'] + random.uniform(-20, 20) * current['fade']
        
        # Fade to center
        result_x = fade_x * (1 - current['fade']) + 640.0 * current['fade']
        result_y = fade_y * (1 - current['fade']) + 360.0 * current['fade']
        
        return result_x, result_y
    
    def process(self):
        """Main processing function"""
        self.frame += 1
        
        # Process both hands
        for hand in ['l', 'r']:
            # Read raw data
            x_raw, y_raw, detected = self.read_hand(hand)
            
            # Check if valid
            is_valid = (detected > 0.5 and (x_raw != 0 or y_raw != 0))
            
            # Update detection state
            is_active = self.update_detection(hand, is_valid)
            
            if is_active and is_valid:
                # Hand is active and valid
                self.positions[hand]['fade'] = 0.0
                
                # Apply smoothing
                x_smooth, y_smooth = self.smooth_position(hand, x_raw, y_raw)
                
                # Update position
                self.positions[hand]['x'] = x_smooth
                self.positions[hand]['y'] = y_smooth
                
                # Send OSC
                self.send_osc(f'/hand_{hand}/x', x_smooth)
                self.send_osc(f'/hand_{hand}/y', y_smooth)
                self.send_osc(f'/hand_{hand}/detected', 1)
                self.send_osc(f'/hand_{hand}/fade', 0.0)
                
            else:
                # Hand not active - apply fade
                self.positions[hand]['active'] = False
                
                # Get faded position
                fade_x, fade_y = self.apply_fade(hand)
                
                # Send faded position
                self.send_osc(f'/hand_{hand}/x', fade_x)
                self.send_osc(f'/hand_{hand}/y', fade_y)
                self.send_osc(f'/hand_{hand}/detected', 0)
                self.send_osc(f'/hand_{hand}/fade', self.positions[hand]['fade'])
        
        # Debug output every 60 frames
        if self.frame % 60 == 0:
            print(f"Frame {self.frame}:")
            for hand in ['l', 'r']:
                status = "ACTIVE" if self.positions[hand]['active'] else "FADING"
                x, y = int(self.positions[hand]['x']), int(self.positions[hand]['y'])
                print(f"  {hand.upper()}: {status} at ({x}, {y})")

# Create global instance
if '_hp_instance' not in globals():
    _hp_instance = HandProcessor()

# Public function for Execute DAT
def process_hands():
    """Call this from Execute DAT"""
    _hp_instance.process()