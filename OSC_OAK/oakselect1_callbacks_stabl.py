# oakselect1_callbacks.py
# Attached to oakselect_joints CHOP

import depthai as dai

# Debug counter
_debug_frame = 0

# Simple state for persistence
_state = {
    'left': {'detected': False, 'persist': 0, 'x': [640.0]*21, 'y': [360.0]*21},
    'right': {'detected': False, 'persist': 0, 'x': [640.0]*21, 'y': [360.0]*21}
}

def onSetupParameters(oakSelectOp):
    page = oakSelectOp.appendCustomPage('Hand Tracking')
    
    p = page.appendInt('Persistence', label='Persistence Frames')
    p.default = 3
    p.min = 0
    p.max = 10
    
    p = page.appendFloat('Confidence', label='Min Confidence')
    p.default = 0.4
    p.min = 0.1
    p.max = 1.0
    
    # Debug toggle
    p = page.appendToggle('Debug', label='Debug Output')
    p.default = True
    
    return

def onReceiveBuffer(oakSelectOp, oakBuffer: dai.Buffer):
    global _debug_frame, _state
    _debug_frame += 1
    
    # Check debug mode
    debug_mode = False
    try:
        if hasattr(oakSelectOp.par, 'Debug'):
            debug_mode = oakSelectOp.par.Debug.eval()
    except:
        pass
    
    # Setup output structure
    oakSelectOp.clear()
    oakSelectOp.start = 0
    oakSelectOp.numSamples = 21  # IMPORTANT: 21 joints per hand
    
    # Create channels (21 samples each) - This is for VISUALIZATION
    channels = {}
    for hand in ['l', 'r']:
        channels[hand] = {
            'x': oakSelectOp.appendChan(f'hand_{hand}:tx'),
            'y': oakSelectOp.appendChan(f'hand_{hand}:ty'),
            'z': oakSelectOp.appendChan(f'hand_{hand}:tz'),
            'd': oakSelectOp.appendChan(f'hand_{hand}:detected')
        }
    
    # 3D channel
    use3d = oakSelectOp.appendChan('use3D')
    use3d.vals = [0]
    
    # Default all to center position
    center_list = [640.0] * 21
    height_list = [360.0] * 21
    
    for hand in ['l', 'r']:
        channels[hand]['x'].vals = center_list.copy()
        channels[hand]['y'].vals = height_list.copy()
        channels[hand]['z'].vals = [0.0] * 21
        channels[hand]['d'].vals = [0]
    
    # Get parameters
    persistence = 3
    min_confidence = 0.4
    try:
        if hasattr(oakSelectOp.par, 'Persistence'):
            persistence = int(oakSelectOp.par.Persistence.eval())
        if hasattr(oakSelectOp.par, 'Confidence'):
            min_confidence = float(oakSelectOp.par.Confidence.eval())
    except:
        pass
    
    # Get tracker
    tracker = None
    try:
        if hasattr(oakSelectOp.par, 'chop'):
            chop_path = oakSelectOp.par.chop.eval()
            parent_op = op(chop_path)
            if parent_op:
                tracker = parent_op.fetch('tracker', None)
                if debug_mode and tracker:
                    print(f"[Callback] Frame {_debug_frame}: Tracker found")
                elif debug_mode:
                    print(f"[Callback] Frame {_debug_frame}: NO TRACKER")
    except Exception as e:
        if debug_mode:
            print(f"[Callback] Frame {_debug_frame}: Error getting tracker: {e}")
        tracker = None
    
    if not tracker:
        if debug_mode:
            print(f"[Callback] Frame {_debug_frame}: Using persisted data")
        
        # Use persisted data if available
        for hand_key, hand_letter in [('left', 'l'), ('right', 'r')]:
            if _state[hand_key]['persist'] > 0:
                channels[hand_letter]['x'].vals = _state[hand_key]['x'].copy()
                channels[hand_letter]['y'].vals = _state[hand_key]['y'].copy()
                channels[hand_letter]['d'].vals = [0]  # 0 = persisting, not detected
                _state[hand_key]['persist'] -= 1
        return
    
    # Get camera height
    height = 720
    try:
        if hasattr(oakSelectOp.par, 'Res'):
            res = oakSelectOp.par.Res.eval()
            if len(res) > 1:
                height = res[1]
    except:
        pass
    
    # Process hands from tracker
    current_detections = {'left': False, 'right': False}
    
    try:
        hands = tracker.next_frame(oakBuffer)
    except Exception as e:
        if debug_mode:
            print(f"[Callback] Frame {_debug_frame}: Error getting hands: {e}")
        hands = []
    
    if hands:
        if debug_mode:
            print(f"[Callback] Frame {_debug_frame}: {len(hands)} hand(s)")
        
        for hand in hands:
            try:
                # Skip if missing attributes
                if not hasattr(hand, 'label') or not hasattr(hand, 'landmarks'):
                    continue
                
                # Check confidence
                confidence = 1.0
                if hasattr(hand, 'lm_score'):
                    confidence = hand.lm_score
                
                if confidence < min_confidence:
                    continue
                
                # Determine hand side
                is_left = True  # Default
                if hand.label and len(hand.label) > 0:
                    label_str = str(hand.label[0]).lower()
                    is_left = (label_str == 'l')
                
                hand_key = 'left' if is_left else 'right'
                hand_letter = 'l' if is_left else 'r'
                
                # Get landmarks
                landmarks = hand.landmarks.tolist()
                
                x_coords = []
                y_coords = []
                
                # Process first 21 landmarks (ALL JOINTS FOR VISUALIZATION)
                for i in range(min(21, len(landmarks))):
                    landmark = landmarks[i]
                    if len(landmark) >= 2:
                        x_coords.append(float(landmark[0]))
                        y_coords.append(height - float(landmark[1]))  # Flip Y
                    else:
                        x_coords.append(0.0)
                        y_coords.append(0.0)
                
                # Pad to 21
                while len(x_coords) < 21:
                    x_coords.append(0.0)
                    y_coords.append(0.0)
                
                current_detections[hand_key] = True
                
                # Update state
                _state[hand_key]['detected'] = True
                _state[hand_key]['persist'] = persistence
                _state[hand_key]['x'] = x_coords[:21].copy()
                _state[hand_key]['y'] = y_coords[:21].copy()
                
                # Output to channels (THIS IS WHAT MAKES VISUALIZATION WORK)
                channels[hand_letter]['x'].vals = x_coords[:21]
                channels[hand_letter]['y'].vals = y_coords[:21]
                channels[hand_letter]['d'].vals = [1]  # 1 = detected
                
                if debug_mode:
                    print(f"[Callback]   {hand_letter.upper()} hand: ({x_coords[0]:.1f}, {y_coords[0]:.1f})")
                
            except Exception as e:
                if debug_mode:
                    print(f"[Callback]   Error processing hand: {e}")
                continue
    
    # Apply persistence for undetected hands
    for hand_key, hand_letter in [('left', 'l'), ('right', 'r')]:
        if not current_detections[hand_key]:
            if _state[hand_key]['persist'] > 0:
                # Use persisted position
                channels[hand_letter]['x'].vals = _state[hand_key]['x'].copy()
                channels[hand_letter]['y'].vals = _state[hand_key]['y'].copy()
                channels[hand_letter]['d'].vals = [0]  # 0 = persisting
                _state[hand_key]['persist'] -= 1
                _state[hand_key]['detected'] = False
            else:
                # Reset to center
                _state[hand_key]['detected'] = False
    
    # Debug output
    if debug_mode and _debug_frame % 60 == 0:
        print(f"[Callback] Frame {_debug_frame} summary:")
        for hand in ['l', 'r']:
            detected = channels[hand]['d'].vals[0]
            x_val = channels[hand]['x'].vals[0] if len(channels[hand]['x'].vals) > 0 else 0
            y_val = channels[hand]['y'].vals[0] if len(channels[hand]['y'].vals) > 0 else 0
            status = "DETECTED" if detected > 0.5 else "PERSISTING" if detected == 0 else "LOST"
            print(f"  {hand.upper()}: {status} at ({x_val:.1f}, {y_val:.1f})")