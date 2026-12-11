# MATLAB RoadRunner MCP Server

This repository provides a Python [FastMCP](https://github.com/jlowin/fastmcp)
server that exposes MATLAB RoadRunner map, scene, vehicle-simulation, and asset
operations as MCP tools and a binary asset resource. It is designed to be
launched as a subprocess by the companion
[MVP-BACKEND](https://github.com/SAMAKSH-MANDIL/MVP-BACKEND) chat service; it is
not an HTTP API.

## Requirements

- Python compatible with the installed FastMCP release
- FastMCP
- MATLAB with MATLAB Engine for Python installed for that MATLAB release
- MATLAB RoadRunner and a RoadRunner project containing an `Assets` directory
- The MATLAB helper functions from the
  [MATLAB repository](https://github.com/SAMAKSH-MANDIL/MATLAB)

Install FastMCP in the Python environment used to launch the server. Install
MATLAB Engine for Python using the instructions supplied with your MATLAB
installation; its installation is tied to the MATLAB version and Python
environment. This repository does not currently include a dependency manifest.

## Configure and run

Edit the configuration constants near the top of `mcp_server.py` for your
machine:

- `MATLAB_LIB_PATH` — folder containing the `.m` helper functions
- `BASE_DIR` — RoadRunner project root, which contains `Assets`
- `SHARED_ENGINE_NAME` — name used to connect to or share the MATLAB engine

The backend's MCP client also needs to point to this repository's
`mcp_server.py` and to the Python interpreter where FastMCP and MATLAB Engine
are installed. Its current command paths are local Windows paths; see the
backend README.

Run the server in that configured environment:

```bash
python mcp_server.py
```

The server uses FastMCP's default transport and is intended to be started by an
MCP client over standard input/output. Start it through the backend or another
compatible MCP client rather than as a web service.

## Exposed tools

- `list_roadrunner_assets_tool` — list paths allowed by the server's
  `ALLOWED_FILES` allowlist
- `generate_roads_hd_map` — create/extend an HD map from an `Nx2` or `Nx3`
  centerline and save a scene
- `generate_static_scene` — add static objects at supplied coordinates using a
  project asset path
- `import_osm_to_roadrunner` — download and import an OpenStreetMap area around
  a latitude/longitude and extent
- `run_vehicle_on_latest_rrhd` — create a scene and run a vehicle scenario from
  the latest RRHD stack entry
- `spawn_vehicles_on_lane` — add one or more vehicles to a scene and run a
  scenario, optionally using supplied world-coordinate spawn positions
- `undo_last_scene` — remove the latest RRHD entry and rebuild a scene

The `rr://asset/{path}` resource reads a project asset as binary data. Paths
must be in `ALLOWED_FILES`; update that allowlist when assets are added or
removed. Paths are resolved relative to `BASE_DIR` under `Assets/`.

## Notes

- The server lazily connects to a shared MATLAB engine named
  `SHARED_ENGINE_NAME` or starts a new engine, then adds `MATLAB_LIB_PATH`.
- RoadRunner is attached to if already running; otherwise the server attempts
  to open the project passed to the tool.
- OSM import requires MATLAB Automated Driving Toolbox and internet access.
- MATLAB and RoadRunner must be installed and licensed on the machine running
  the MCP server. A Python-only environment is not sufficient.
- Do not commit local credentials or machine-specific configuration.
