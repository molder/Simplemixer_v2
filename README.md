# simplemixer_v2
+preset_seq_load
   
    # SimpleMixer System - Complete Documentation
    
    ## 📋 Overview
    
    SimpleMixer is a TouchDesigner system for managing multiple TOX files with sequential loading, preset management, and dynamic activation control. The system ensures only specified TOX components are active while keeping all others deactivated for performance optimization.
    
    PATH CHECKER AND FIXER
    
    - Your project folder: C:
        
        \Users\cc2\Documents\250206_TowerOfSUN\mixer_performance\FUSION_SM_OSC_
        TouchDesigner project: C:/Users/cc2/Documents/250206_TowerOfSUN/mixer_performance/FUSION_SM_OSC_
        
    
    📋 Available functions in this script:
    
    - check_tox_paths() - Check all TOX for absolute paths
    - fix_absolute_paths() - Fix all absolute paths
    - quick_check() - Quick check of first 10 TOX
    - create_fix_utility() - Create the utility script
    ================================================================================
    python >>>
    
    ## 🏗️ System Architecture
    
    ```
    /simplemixer/
    ├── base_tox/                    # TOX container
    │   ├── tox1, tox2, tox3, ...   # TOX components (up to 50)
    │   ├── replicator1              # Creates TOX structure
    │   ├── replicator1_callbacks    # Loading logic
    │   └── tox_controller           # tox_manager instance
    ├── active_tox_old               # Activation control table
    ├── container_gui/               # GUI components
    └── Assets/
        ├── tox/                     # TOX file storage
        └── Presets/                 # Preset storage
            ├── topright/
            ├── topleft/
            ├── bottomright/
            └── bottomleft/
    
    ```
    
    ## 🔧 Core Features
    
    ### 1. **Sequential TOX Loading**
    
    - Loads TOX files one at a time to prevent system overload
    - Waits for each TOX to fully initialize before loading the next
    - Automatically triggered when replicator creates new components
    
    ### 2. **Table-Based Activation Control**
    
    - Uses `/simplemixer/active_tox_old` table to control which TOX are active
    - Only TOX listed in cells (1,1), (1,2), (1,3), (1,4) remain active
    - All other TOX are automatically deactivated
    
    ### 3. **ToxManager Integration**
    
    - Centralized TOX management with `deactivate_all_except()` method
    - Tracks all TOX states and positions
    - Handles transitions between different TOX
    
    ### 4. **Preset System**
    
    - Saves and loads parameter states for each TOX position
    - Supports expressions and parameter modes
    - Automatic menu updates based on available presets
    
    ## 🚀 Quick Start Guide
    
    ### Initial Setup
    
    1. **Place TOX files** in `Assets/tox/` folder
    2. **Configure activation table** in `/simplemixer/active_tox_old`:
        - Cell (1,1): First active TOX (e.g., "tox1")
        - Cell (1,2): Second active TOX (e.g., "tox4")
        - Cell (1,3): Third active TOX (e.g., "tox5")
        - Cell (1,4): Fourth active TOX (e.g., "tox11")
    
    ### Loading TOX Files
    
    ```python
    # In Textport or from replicator1_callbacks:
    full_load_sequence()  # Complete load and activation
    
    ```
    
    ### Managing Presets
    
    ```python
    # Available preset functions (from preset_utils.py):
    save()      # Save current state as preset
    load()      # Load preset
    delete()    # Delete preset
    refresh()   # Refresh preset menus
    
    ```
    
    ## 📖 Detailed Usage
    
    ### 1. **Automatic Loading (Recommended)**
    
    When the replicator creates TOX components, it automatically:
    
    1. Creates the TOX structure
    2. Waits 10 frames
    3. Calls `full_load_sequence()`
    4. Loads all TOX files sequentially
    5. Activates only TOX specified in the table
    
    ### 2. **Manual Control Functions**
    
    ```python
    # Status and Information
    show_detailed_status()       # Show current TOX states
    show_available_files()       # List all available .tox files
    
    # Loading Operations
    load_all_files_auto()        # Load all files automatically
    load_specific_files([0,1,2]) # Load specific files by index
    
    # Activation Control
    update_activation_from_table() # Refresh activation from table
    force_deactivate_all()        # Deactivate all TOX immediately
    
    ```
    
    ### 3. **Preset Operations**
    
    The preset system automatically:
    
    - Detects the current TOX file for each position
    - Creates preset directories if needed
    - Updates dropdown menus with available presets
    - Handles parameter modes and expressions during save/load
    
    ## ⚙️ Configuration
    
    ### Table Format (`active_tox_old`)
    
    ```
    Row 1: [tox1, tox4, tox5, tox11, ...]
    
    ```
    
    - Only the first 4 cells in row 1 are used
    - Enter TOX names that should remain active
    - Other TOX will be automatically deactivated
    
    ### Folder Structure
    
    ```
    Assets/
    ├── tox/          # Store all .tox files here
    └── Presets/      # Auto-created preset structure
        ├── topright/    # Presets for top-right position
        ├── topleft/     # Presets for top-left position
        ├── bottomright/ # Presets for bottom-right position
        └── bottomleft/  # Presets for bottom-left position
    
    ```
    
    ## 🔄 Workflow Example
    
    ### Typical Session:
    
    1. **Startup**: Replicator creates TOX structure → automatic sequential load
    2. **Activation**: Only TOX in table stay active, others are deactivated
    3. **Performance**: Use GUI to switch between active TOX
    4. **Presets**: Save/Load parameter states for each position
    5. **Cleanup**: System automatically manages TOX activation states
    
    ### Adding New TOX Files:
    
    1. Add `.tox` files to `Assets/tox/` folder
    2. Run `load_all_files_auto()` to load them
    3. Update table if you want new TOX to be active
    
    ## 🛠️ Troubleshooting
    
    ### Common Issues:
    
    1. **TOX not loading sequentially**
        - Check `replicator1_callbacks` script
        - Ensure `full_load_sequence()` is called
        - Verify TOX files exist in `Assets/tox/`
    2. **Wrong TOX are active**
        - Check `/simplemixer/active_tox_old` table
        - Verify entries are in cells (1,1) through (1,4)
        - Run `update_activation_from_table()`
    3. **Preset menus not updating**
        - Check `preset_utils.py` is loaded
        - Run `refresh()` function
        - Verify preset directory structure
    4. **Performance issues**
        - Too many active TOX? Reduce table entries
        - Large TOX files? Consider optimizing
        - Run `force_deactivate_all()` then reactivate needed TOX
    
    ### Debug Commands:
    
    ```python
    test_connection()           # Test tox_manager connection
    show_current_status()       # Quick status check
    simple_load_test()          # Test loading one file
    
    ```
    
    ## 📈 Performance Tips
    
    1. **Keep only necessary TOX active** - Use table to control activation
    2. **Use sequential loading** - Prevents system overload
    3. **Regular cleanup** - Deactivate unused TOX
    4. **Optimize preset count** - Too many presets can slow menu updates
    5. **Monitor memory usage** - Large TOX files consume more resources
    
    ## 🔗 Integration Points
    
    ### With ToxManager:
    
    - `deactivate_all_except()` - Core activation control
    - `update_tox_state()` - State tracking
    - `start_transition()` - TOX switching
    
    ### With GUI:
    
    - Dropdown menus for preset selection
    - Position-based preset management
    - Real-time status updates
    
    ### With External Systems:
    
    - OSC control (if implemented)
    - Timeline integration
    - External scripting via Textport
    
    ## 📝 Version Notes
    
    ### Current Features:
    
    - ✅ Sequential TOX loading with waiting
    - ✅ Table-based activation control
    - ✅ tox_manager integration
    - ✅ Preset save/load system
    - ✅ Automatic menu updates
    - ✅ Error handling and fallbacks
    
    ### Future Enhancements:
    
    - OSC parameter control
    - Timeline integration
    - Batch preset operations
    - Performance monitoring dashboard
    - Auto-backup system
    
    ## 🆘 Getting Help
    
    ### Check Logs:
    
    - Textport output during loading
    - Error messages in red
    - Success confirmation messages
    
    ### Test Components:
    
    ```python
    # Run these to verify system health:
    test_connection()
    show_detailed_status()
    show_available_files()
    
    ```
    
    ### Reset if Needed:
    
    ```python
    force_deactivate_all()  # Deactivate everything
    full_load_sequence()    # Reload everything fresh
    
    ```
    
    ---
    
    ## 🎯 Quick Reference Card
    
    **Essential Commands:**
    
    ```
    full_load_sequence()     - Complete reload
    show_detailed_status()   - Check current state
    update_activation_from_table() - Refresh from table
    load_all_files_auto()    - Load all available files
    
    ```
    
    **Table Configuration:**
    
    ```
    Cell (1,1): First active TOX
    Cell (1,2): Second active TOX
    Cell (1,3): Third active TOX
    Cell (1,4): Fourth active TOX
    
    ```
    
    **Folder Structure:**
    
    ```
    Assets/tox/        - TOX files go here
    Assets/Presets/    - Auto-created preset folders
    
    ```
    
    **Preset Operations:**
    
    ```
    save()    - Save current state
    load()    - Load saved preset
    delete()  - Delete preset
    refresh() - Update menus
    
    ```
    
    ---
    
    *Last Updated: [Current Date]System: SimpleMixer with Sequential Loading & Preset ManagementTouchDesigner Version: 2023.12120+*
