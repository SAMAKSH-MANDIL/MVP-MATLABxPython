# mcp_server.py
#
# MCP server exposing your MATLAB RoadRunner utilities as tools,
# and RoadRunner Assets as MCP resources.
#
# Uses:
#   - fastmcp for MCP server
#   - matlab.engine for calling your MATLAB functions
#
# NOTES:
#   - No project paths / rrhd / scene / scenario names are hardcoded.
#   - All such values are passed from the MCP client (LLM + user).
#   - Only MATLAB_LIB_PATH (location of your .m files) and BASE_DIR
#     (RoadRunner project folder) are fixed here.

from fastmcp import FastMCP
import matlab.engine
import matlab
from typing import List, Optional
from pathlib import Path



app = FastMCP("matlab-roadrunner-tools")

# MATLAB code folder (your .m files)
MATLAB_LIB_PATH = r"C:\code\Research\MATLAB"

# RoadRunner project base directory (folder that contains 'Assets')
BASE_DIR = Path(
    r"C:\Users\samak\OneDrive\Documents\SIH_V1\New RoadRunner Project"
)

_ENGINE = None
SHARED_ENGINE_NAME = "RRSession"  # same as in your test_v1.m (matlab.engine.shareEngine)


ALLOWED_FILES: set[str] = {
 
  

    # Buildings
    "Assets/Buildings/BusDepot_84mx86m_3storey.fbx_rrx",
    "Assets/Buildings/BusDepot_84mx86m_3storey.fbx_rrx.rrmeta",
    "Assets/Buildings/BusStation_20mx100m_1storey.fbx_rrx",
    "Assets/Buildings/BusStation_20mx100m_1storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_14mX15m_Corner_01_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_14mX15m_Corner_01_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_14mX15m_Corner_02_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_14mX15m_Corner_02_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_15mX15m_01_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_15mX15m_01_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_15mX15m_02_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_15mX15m_02_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_15mX30m_01_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_15mX30m_01_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_15mX30m_11storey.fbx_rrx",
    "Assets/Buildings/Downtown_15mX30m_11storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_15mX30m_Corner_10storey.fbx_rrx",
    "Assets/Buildings/Downtown_15mX30m_Corner_10storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_20mX30m_Corner_02_3storey.fbx_rrx",
    "Assets/Buildings/Downtown_20mX30m_Corner_02_3storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX15m_01_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mX15m_01_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX30m_02_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mX30m_02_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX30m_6storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mX30m_6storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX30m_8storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mX30m_8storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX30m_Corner_01_2storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mX30m_Corner_01_2storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mx30m_Corner_01_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mx30m_Corner_01_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX30m_OffsetHeights.fbx_rrx",
    "Assets/Buildings/Downtown_30mX30m_OffsetHeights.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_30mX45m_Corner_5storey.fbx_rrx",
    "Assets/Buildings/Downtown_30mX45m_Corner_5storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_60mX60m_01_10storey.fbx_rrx",
    "Assets/Buildings/Downtown_60mX60m_01_10storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_6mX15m_01_2storey.fbx_rrx",
    "Assets/Buildings/Downtown_6mX15m_01_2storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_6mX15m_02_2storey.fbx_rrx",
    "Assets/Buildings/Downtown_6mX15m_02_2storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_8mX15m_01_4storey.fbx_rrx",
    "Assets/Buildings/Downtown_8mX15m_01_4storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_8mX15m_02_4storey.fbx_rrx",
    "Assets/Buildings/Downtown_8mX15m_02_4storey.fbx_rrx.rrmeta",
    "Assets/Buildings/Downtown_9mX14m_01_1storey.fbx_rrx",
    "Assets/Buildings/Downtown_9mX14m_01_1storey.fbx_rrx.rrmeta",
    "Assets/Buildings/GasStation_38mx30m_1storey.fbx_rrx",
    "Assets/Buildings/GasStation_38mx30m_1storey.fbx_rrx.rrmeta",
    "Assets/Buildings/GasStation_Sign01.fbx_rrx",
    "Assets/Buildings/GasStation_Sign01.fbx_rrx.rrmeta",

    # Buildings/Houses
    "Assets/Buildings/Houses/House01_BeachColors.fbx_rrx",
    "Assets/Buildings/Houses/House01_BeachColors.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House01_Blue.fbx_rrx",
    "Assets/Buildings/Houses/House01_Blue.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House01_Cream.fbx_rrx",
    "Assets/Buildings/Houses/House01_Cream.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House04_BeachColors.fbx_rrx",
    "Assets/Buildings/Houses/House04_BeachColors.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House04_Blue.fbx_rrx",
    "Assets/Buildings/Houses/House04_Blue.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House04_Cream.fbx_rrx",
    "Assets/Buildings/Houses/House04_Cream.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House08_BeachColors.fbx_rrx",
    "Assets/Buildings/Houses/House08_BeachColors.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House08_Blue.fbx_rrx",
    "Assets/Buildings/Houses/House08_Blue.fbx_rrx.rrmeta",
    "Assets/Buildings/Houses/House08_Cream.fbx_rrx",
    "Assets/Buildings/Houses/House08_Cream.fbx_rrx.rrmeta",

    # Damage
   
    # Extrusions
   

    # Markings
   
    "Assets/Markings/SolidDoubleWhite.rrlms.rrmeta",
    "Assets/Markings/SolidDoubleYellow.rrlms.rrmeta",
    "Assets/Markings/SolidSingleWhite.rrlms.rrmeta",
    

    # Props/Construction
   

    # Props/ElectricPoles
    
    # Props/Misc
    

    # Props/TrafficControl
  

    # Props/trees
    
    "Assets/Props/trees/Bush_Sm01.fbx",
    "Assets/Props/trees/Bush_Sm02.fbx_rrx",
   
    "Assets/Props/trees/Cypress_Med01.fbx_rrx",
    "Assets/Props/trees/Cypress_Sm01.fbx_rrx",
    "Assets/Props/trees/Elm01.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg01.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg02.fbx_rrx",
    
  
    # RoadStyles
    "Assets/RoadStyles/CountryRoad.rrrs.rrmeta",
    "Assets/RoadStyles/Highway.rrrs.rrmeta",
    "Assets/RoadStyles/HighwayPassing.rrrs.rrmeta",
    "Assets/RoadStyles/MainStreetCenterTurn.rrrs.rrmeta",
   
    "Assets/RoadStyles/Ramp.rrrs.rrmeta",
    "Assets/RoadStyles/Residential.rrrs.rrmeta",
    "Assets/RoadStyles/ResidentialMarked.rrrs.rrmeta",
    "Assets/RoadStyles/Simple.rrrs.rrmeta",

    # Scene Templates
   

    # Scene Templates/germany
    

    # Scene Templates/ParkingLot
   

    # Scene Templates/UK
   

    # Signs/UK (sample)
   

    # Stencils

    # Stencils/UK
   
    # Vehicles
    "Assets/Vehicles/Ambulance.fbx_rrx",
    
    "Assets/Vehicles/Sedan.fbx",
    "4.fbx_rrx",
    "Assets/Vehicles/Suv.fbx_rrx",
    
    #Auto-rickshaw
    "Assets/ASSETS_LIBRARY/Auto-rickshaw/source/Auto.fbx_rrx",
    "Assets/ASSETS_LIBRARY/Auto-rickshaw/source/Auto.fbx.rrmeta_rrx",

    #Concrete-pipe
    "Assets/ASSETS_LIBRARY/Concrete-pipe/source/concrete pipe.fbx_rrx",

    #Cow
    "Assets/ASSETS_LIBRARY/Cow/FLECKVIEH Cow.glb_rrx",
    
    #Food-stall
    "Assets/ASSETS_LIBRARY/Food-stall/source/Food Stall 6.glb_rrx",
    
    #Petrol-pump
    "Assets/ASSETS_LIBRARY/Petrol-pump/source/stacja.fbx_rrx",

    #Phothole
    "Assets/ASSETS_LIBRARY/Phothole/mesh.obj_rrx",
    "Assets/ASSETS_LIBRARY/Phothole/scaniverse-20210919-182926.obj_rrx",
    "Assets/ASSETS_LIBRARY/Phothole/textured_mesh.glb_rrx",

    #Police-Barricade
    "Assets/ASSETS_LIBRARY/Police-Barricade/PlasticJerseyBarricade.fbx_rrx",
    
    #telha
    "Assets/ASSETS_LIBRARY/telha/thela.fbx_rrx",

    #Truck
    "Assets/ASSETS_LIBRARY/Truck/uploads-files-2800745-DumpTruck.fbx_rrx",




}


def get_matlab_engine() -> matlab.engine.MatlabEngine:
    """
    Lazily attach to or start a MATLAB engine, and add your library path.
    """
    global _ENGINE
    if _ENGINE is not None:
        return _ENGINE
    try:
        print(f"[MCP] Trying to connect to shared MATLAB engine '{SHARED_ENGINE_NAME}'...")
        _ENGINE = matlab.engine.connect_matlab(SHARED_ENGINE_NAME)
        print("[MCP] Connected to existing shared MATLAB engine.")
    except Exception:
        print("[MCP] No shared engine found. Starting a new MATLAB engine...")
        _ENGINE = matlab.engine.start_matlab()
        try:
            _ENGINE.eval(
                f"matlab.engine.shareEngine('{SHARED_ENGINE_NAME}');",
                nargout=0
            )
            print(f"[MCP] Shared engine as '{SHARED_ENGINE_NAME}'.")
        except Exception:
    
            pass

    # Ensure your MATLAB folder (with all .m files) is on the path
    _ENGINE.addpath(MATLAB_LIB_PATH, nargout=0)
    return _ENGINE


def get_rr_app(eng: matlab.engine.MatlabEngine, rr_proj: str):
    """
    Get a RoadRunner application object for a given project folder.

    Behavior:
    - First, try to attach to an existing RoadRunner instance (roadrunner.connect()).
    - If no instance is found, then it will launch a new one (roadrunner(rr_proj)).

    """
    try:
        # Try to connect to an already open RoadRunner instance
        rrApp = eng.eval("roadrunner.connect();", nargout=1)
        print("[MCP] Attached to existing RoadRunner via roadrunner.connect()")
        return rrApp
    except Exception as e:
        print("[MCP] roadrunner.connect() failed:", repr(e))
        print("[MCP] No existing RoadRunner instance. Launching a new one...")
        rrApp = eng.roadrunner(rr_proj)
        print("[MCP] New RoadRunner started with project:", rr_proj)
        return rrApp


@app.resource(
    "rr://asset/{path}",
    description=(
        "Read RoadRunner assets from the project. "
        "The 'path' must be one of the whitelisted relative paths under Assets/."
    ),
    mime_type="application/octet-stream",
)
def get_roadrunner_asset(path: str) -> bytes:
    """
    Read a RoadRunner asset file as binary data.

    Usage examples (from an MCP client):
      - rr://asset/Assets/BigTown_HDMap.rrhd
      - rr://asset/Assets/Vehicles/Ambulance.fbx_rrx
    """
    # Normalize slashes
    rel = path.replace("\\", "/")

    # Accept either "Assets/..." or just "Vehicles/..." etc.
    if not rel.startswith("Assets/"):
        rel = f"Assets/{rel}"

    if rel not in ALLOWED_FILES:
        raise FileNotFoundError(f"Path not allowed: {rel}")

    full_path = BASE_DIR / rel
    if not full_path.exists():
        raise FileNotFoundError(f"File does not exist on disk: {full_path}")

    return full_path.read_bytes()


@app.tool()
def list_roadrunner_assets_tool() -> list[str]:
    """
    Return list of allowed RoadRunner asset paths (same as resource rr://assets/list)
    """
    return sorted(ALLOWED_FILES)

@app.tool()
def generate_roads_hd_map(
    rr_proj: str,
    rrhd_name: str,
    scene_name: str,
    road_centers: List[List[float]],
    lane_width: float = 3.5,
    num_lanes_forward: int = 1,
    num_lanes_backward: int = 1,
) -> str:
    """
    Wraps MATLAB generateRoadsHdMap.m

    Parameters
    ----------
    rr_proj : str
        RoadRunner project folder path (from the project path or from user if not given).
    rrhd_name : str
        Output .rrhd filename (e.g. "Roads_01.rrhd").
    scene_name : str
        Output .rrscene filename (e.g. "Roads_01.rrscene").
    road_centers : List[List[float]]
        Nx2 or Nx3 list of [x,y] or [x,y,z] points for road centerline.
    lane_width : float, optional
        Per-lane width (meters).
    num_lanes_forward : int, optional
        Number of forward lanes.
    num_lanes_backward : int, optional
        Number of backward lanes.

    Returns
    -------
    str
        Status message.
    """

    if road_centers is None or len(road_centers) < 2:
        raise ValueError("road_centers must have at least 2 points.")

    eng = get_matlab_engine()

    # Convert Python list-of-lists to MATLAB double matrix
    rc = matlab.double(road_centers)

    # Attach/create RoadRunner app for this project
    rrApp = get_rr_app(eng, rr_proj)

    eng.eval("disp('>>> FastMCP: generateRoadsHdMap called');", nargout=0)

    eng.generateRoadsHdMap(
        rrApp,
        rr_proj,
        rrhd_name,
        scene_name,
        rc,
        float(lane_width),
        float(num_lanes_forward),
        float(num_lanes_backward),
        nargout=0,
    )

    return f"OK: generateRoadsHdMap finished. RRHD='{rrhd_name}', scene='{scene_name}'."

@app.tool()
def generate_static_scene(
    rr_proj: str,
    rrhd_name: str,
    scene_name: str,
    xs: List[float],
    ys: List[float],
    zs: List[float],
    asset_path: str,
    object_id_prefix: str,
) -> str:
    """
    Wraps MATLAB generateStaticScene.m

    Parameters
    ----------
    rr_proj : str
        RoadRunner project folder.
    rrhd_name : str
        Output .rrhd filename (e.g. "Static_01.rrhd").
    scene_name : str
        Output .rrscene filename.
    xs, ys, zs : List[float]
        Coordinates of static objects (same length).
    asset_path : str
        Project-relative asset path (e.g. "Assets/Props/Trees/Tree.fbx").
    object_id_prefix : str
        Prefix for object IDs (e.g. "Tree" or "Building").

    Returns
    -------
    str
        Status message.
    """
    if xs is None or ys is None or zs is None:
        raise ValueError("xs, ys, zs must all be provided.")
    if not (len(xs) == len(ys) == len(zs)):
        raise ValueError("xs, ys, zs must have the same length.")

    eng = get_matlab_engine()

    # Column vectors for MATLAB
    X = matlab.double([[float(v)] for v in xs])
    Y = matlab.double([[float(v)] for v in ys])
    Z = matlab.double([[float(v)] for v in zs])

    rrApp = get_rr_app(eng, rr_proj)

    eng.eval("disp('>>> FastMCP: generateStaticScene called');", nargout=0)

    eng.generateStaticScene(
        rrApp,
        rr_proj,
        rrhd_name,
        scene_name,
        X,
        Y,
        Z,
        asset_path,
        object_id_prefix,
        nargout=0,
    )

    return f"OK: generateStaticScene finished. RRHD='{rrhd_name}', scene='{scene_name}'."

@app.tool()
def import_osm_to_roadrunner(
    rr_proj: str,
    center_lat: float,
    center_lon: float,
    extent_meters: float,
    rrhd_name: str,
    scene_name: str,
) -> str:
    """
    Wraps MATLAB importOsmToRoadRunner.m

    Parameters
    ----------
    rr_proj : str
        RoadRunner project folder.
    center_lat : float
        Center latitude.
    center_lon : float
        Center longitude.
    extent_meters : float
        Half-width of ROI (meters).
    rrhd_name : str
        Output .rrhd filename.
    scene_name : str
        Output .rrscene filename.

    Returns
    -------
    str
        Status message.
    """
    eng = get_matlab_engine()
    rrApp = get_rr_app(eng, rr_proj)

    eng.eval("disp('>>> FastMCP: importOsmToRoadRunner called');", nargout=0)

    eng.importOsmToRoadRunner(
        rrApp,
        rr_proj,
        float(center_lat),
        float(center_lon),
        float(extent_meters),
        rrhd_name,
        scene_name,
        nargout=0,
    )

    return (
        "OK: importOsmToRoadRunner finished. "
        f"RRHD='{rrhd_name}', scene='{scene_name}'."
    )


@app.tool()
def run_vehicle_on_latest_rrhd(
    rr_proj: str,
    scene_name: str,
    scenario_name: str,
) -> str:
    """
    Wraps MATLAB runVehicleOnLatestRrhd.m

    - Takes latest RRHD from stack
    - Builds a scene from it
    - Picks a forward driving lane
    - Spawns a vehicle and simulates

    Parameters
    ----------
    rr_proj : str
        RoadRunner project folder.
    scene_name : str
        .rrscene filename to save from this latest RRHD.
    scenario_name : str
        .rrscenario filename to save & simulate.

    Returns
    -------
    str
        Status message.
    """
    eng = get_matlab_engine()
    rrApp = get_rr_app(eng, rr_proj)   # ✅ IMPORTANT: reuse / attach RR instance

    eng.eval("disp('>>> FastMCP: runVehicleOnLatestRrhd called');", nargout=0)

    # ✅ Updated MATLAB call signature: rrApp first argument
    eng.runVehicleOnLatestRrhd(
        rrApp,
        rr_proj,
        scene_name,
        scenario_name,
        nargout=0,
    )

    return (
        "OK: runVehicleOnLatestRrhd finished. "
        f"Scene='{scene_name}', scenario='{scenario_name}'."
    )


@app.tool()
def undo_last_scene(
    rr_proj: str,
    scene_name: str,
) -> str:
    """
    Wraps MATLAB undoLastScene.m

    - Pops last RRHD from stack
    - If stack still has entries: rebuilds scene from new top
    - If stack empty: builds a blank scene

    Parameters
    ----------
    rr_proj : str
        RoadRunner project folder.
    scene_name : str
        Output .rrscene filename after undo operation.

    Returns
    -------
    str
        Status message.
    """
    eng = get_matlab_engine()
    rrApp = get_rr_app(eng, rr_proj)

    eng.eval("disp('>>> FastMCP: undoLastScene called');", nargout=0)

    eng.undoLastScene(
        rrApp,
        rr_proj,
        scene_name,
        nargout=0,
    )

    return f"OK: undoLastScene finished. Scene rebuilt as '{scene_name}'."


@app.tool()
def spawn_vehicles_on_lane(
    rr_proj: str,
    scene_name: str,
    scenario_name: str,
    num_vehicles: int = 1,
    spawn_positions: Optional[List[List[float]]] = None,
) -> str:
    """
    Wraps MATLAB spawnVehiclesOnLane.m

    - Uses the latest RRHD from the stack.
    - Picks a forward Driving lane (or first lane if none).
    - Spawns multiple vehicles.
    - If spawn_positions is provided:
        * One vehicle per row [x, y] or [x, y, z] (world coordinates).
        * If rows < num_vehicles -> remaining vehicles auto-placed on lanes.
        * If rows == num_vehicles -> all from given coordinates.
        * If rows > num_vehicles -> add the extra vehicles on lanes.
    - If spawn_positions is None or empty:
        * All vehicles are auto-placed along the  random lanes .
        * never overlapps the cars , trucks and keeps a safe distance between them.

    Parameters
    ----------
    rr_proj : str
        RoadRunner project folder.
    scene_name : str
        Scene (.rrscene) to open/use.
    scenario_name : str
        Scenario (.rrscenario) filename to save & simulate.
    num_vehicles : int, optional
        Total number of vehicles to spawn (default = 1).
    spawn_positions : Optional[List[List[float]]], optional
        Mx2 or Mx3 list of [x,y] or [x,y,z] world coordinates.

    Returns
    -------
    str
        Status message.
    """
    eng = get_matlab_engine()
    rrApp = get_rr_app(eng, rr_proj)

    eng.eval("disp('>>> FastMCP: spawnVehiclesOnLane called');", nargout=0)

    # Convert spawn_positions to MATLAB double matrix (or empty)
    if spawn_positions is None or len(spawn_positions) == 0:
        # Empty double matrix
        sp_mat = matlab.double([])
    else:
        # Validate all rows have same length (2 or 3)
        row_len = len(spawn_positions[0])
        if row_len not in (2, 3):
            raise ValueError("Each spawn_positions row must have length 2 or 3 ([x,y] or [x,y,z]).")
        for row in spawn_positions:
            if len(row) != row_len:
                raise ValueError("All spawn_positions rows must have the same length (2 or 3).")

        sp_mat = matlab.double([[float(v) for v in row] for row in spawn_positions])

    # Call MATLAB function
    eng.spawnVehiclesOnLane(
        rrApp,
        rr_proj,
        scene_name,
        scenario_name,
        float(num_vehicles),
        sp_mat,
        nargout=0,
    )

    return (
        "OK: spawnVehiclesOnLane finished. "
        f"Scene='{scene_name}', scenario='{scenario_name}', num_vehicles={num_vehicles}."
    )

if __name__ == "__main__":
    app.run()