B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"
"$B" --background --factory-startup --python view.py -- "$@" 2>&1 | grep -E "^BB|Error|Trace|line " | cut -c1-330
"$PY" psheet.py previews/ps1.png AlmondWater Battery Medkit Glowstick Fuse Flashlight LampPanel LampTube &
"$PY" psheet.py previews/ps2.png CageLamp FuseBox Outlet Keypad Gauge Valve ExitSign Vent &
"$PY" psheet.py previews/ps3.png Crate MetalShelf Barrel CardboardBox Pallet Toolbox Trolley Generator &
"$PY" psheet.py previews/ps4.png OfficeChair OfficeDesk FoldingChair ElevatorDoor SteelDoor HotelDoor Pipe_Straight Pipe_Elbow Pipe_Flange & wait
