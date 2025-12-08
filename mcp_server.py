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

# ---------------------------------------------------------------------------
# Basic app setup
# ---------------------------------------------------------------------------

app = FastMCP("matlab-roadrunner-tools")

# MATLAB code folder (your .m files)
MATLAB_LIB_PATH = r"C:\code\Research\MATLAB"

# RoadRunner project base directory (folder that contains 'Assets')
BASE_DIR = Path(
    r"C:\Users\samak\OneDrive\Documents\SIH_V1\New RoadRunner Project"
)

_ENGINE = None
SHARED_ENGINE_NAME = "RRSession"  # same as in your test_v1.m (matlab.engine.shareEngine)

# ---------------------------------------------------------------------------
# Whitelisted RoadRunner asset files (for MCP resources)
# ---------------------------------------------------------------------------

ALLOWED_FILES: set[str] = {
    # Root level
    "Assets/BigTownCarsBldgs_HDMap.rrhd",
    "Assets/BigTownCarsBldgs_HDMap.rrhd.rrmeta",
    "Assets/BigTownClosed_HDMap.rrhd",
    "Assets/BigTownClosed_HDMap.rrhd.rrmeta",
    "Assets/BigTown_HDMap.rrhd",
    "Assets/BigTown_HDMap.rrhd.rrmeta",
    "Assets/BuildingsScene.rrhd",
    "Assets/BuildingsScene.rrhd.rrmeta",
    "Assets/CurvedTown_HDMap.rrhd",
    "Assets/CurvedTown_HDMap.rrhd.rrmeta",
    "Assets/DemoStaticMap.rrhd",
    "Assets/DemoStaticMap.rrhd.rrmeta",
    "Assets/IndianTown_HDMap.rrhd",
    "Assets/IndianTown_HDMap.rrhd.rrmeta",
    "Assets/IndiaRealisticRoads.rrhd",
    "Assets/IndiaRealisticRoads.rrhd.rrmeta",
    "Assets/LongRoadBuildings.rrhd",
    "Assets/LongRoadBuildings.rrhd.rrmeta",
    "Assets/LongRoadTrees.rrhd",
    "Assets/LongRoadTrees.rrhd.rrmeta",
    "Assets/LongRoad_6Lane_CenterMark.rrhd",
    "Assets/LongRoad_6Lane_CenterMark.rrhd.rrmeta",
    "Assets/LongRoad_EnvObjects.rrhd",
    "Assets/LongRoad_EnvObjects.rrhd.rrmeta",
    "Assets/LongRoad_Town.rrhd",
    "Assets/LongRoad_Town.rrhd.rrmeta",
    "Assets/MCP_Demo_Map.rrhd",
    "Assets/MCP_Demo_Map.rrhd.rrmeta",
    "Assets/MCP_Everything_Map.rrhd",
    "Assets/MCP_Everything_Map.rrhd.rrmeta",
    "Assets/MegaTown_HDMap.rrhd",
    "Assets/MegaTown_HDMap.rrhd.rrmeta",
    "Assets/RealBigTown_HDMap.rrhd",
    "Assets/RealBigTown_HDMap.rrhd.rrmeta",
    "Assets/RealTownHD.rrhd",
    "Assets/RealTownHD.rrhd.rrmeta",
    "Assets/SingleBuilding.rrhd",
    "Assets/SingleBuilding.rrhd.rrmeta",
    "Assets/Town14Roads.rrhd",
    "Assets/Town14Roads.rrhd.rrmeta",
    "Assets/Town8Roads.rrhd",
    "Assets/Town8Roads.rrhd.rrmeta",
    "Assets/TownRealisticRoads.rrhd",
    "Assets/TownRealisticRoads.rrhd.rrmeta",
    "Assets/Town_HDMap.rrhd",
    "Assets/Town_HDMap.rrhd.rrmeta",

    # Assemblies
    "Assets/Assemblies/ElectricPoles01.rrpa_rrx.rrmeta",
    "Assets/Assemblies/ElectricPoles02.rrpa_rrx.rrmeta",
    "Assets/Assemblies/ElectricPoles03.rrpa_rrx.rrmeta",
    "Assets/Assemblies/ElectricPoles04.rrpa_rrx.rrmeta",
    "Assets/Assemblies/PermittedLeft1.rrpa.rrmeta",
    "Assets/Assemblies/PermittedLeft2.rrpa_rrx.rrmeta",
    "Assets/Assemblies/PermittedLeft3.rrpa_rrx.rrmeta",
    "Assets/Assemblies/ProtectedLeft1.rrpa.rrmeta",
    "Assets/Assemblies/ProtectedLeft2.rrpa_rrx.rrmeta",
    "Assets/Assemblies/ProtectedLeft3.rrpa_rrx.rrmeta",
    "Assets/Assemblies/ProtectedLeft4.rrpa_rrx.rrmeta",
    "Assets/Assemblies/StopSign.rrpa.rrmeta",
    "Assets/Assemblies/YieldSign.rrpa.rrmeta",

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
    "Assets/Damage/AsphaltPatch01.rrpms.rrmeta",
    "Assets/Damage/Cracks01.rrpms_rrx.rrmeta",
    "Assets/Damage/DirtPath01.rrlms_rrx.rrmeta",
    "Assets/Damage/LinearCracks01.rrlms.rrmeta",
    "Assets/Damage/OilPath01.rrlms.rrmeta",
    "Assets/Damage/PartingLines01.rrlms_rrx.rrmeta",
    "Assets/Damage/TarStreaks01.rrlms_rrx.rrmeta",

    # Extrusions
    "Assets/Extrusions/BridgeRailing.rrext.rrmeta",
    "Assets/Extrusions/ConstantSlopeBarrier.rrext.rrmeta",
    "Assets/Extrusions/Fence.rrext.rrmeta",
    "Assets/Extrusions/FShapeBarrier.rrext.rrmeta",
    "Assets/Extrusions/GuardRail.rrext.rrmeta",
    "Assets/Extrusions/GuardRail02.rrext.rrmeta",
    "Assets/Extrusions/HighwayBorderwall01.rrext.rrmeta",
    "Assets/Extrusions/HighwayBorderwall02.rrext.rrmeta",
    "Assets/Extrusions/HighwayBorderwall03.rrext.rrmeta",
    "Assets/Extrusions/HighwayFence01.rrext.rrmeta",
    "Assets/Extrusions/JerseyBarrier.rrext.rrmeta",
    "Assets/Extrusions/LargeFence01.rrext.rrmeta",
    "Assets/Extrusions/MetalFencePost01.rrext.rrmeta",
    "Assets/Extrusions/StandardRailroad01.rrext.rrmeta",
    "Assets/Extrusions/StandardRailroad02.rrext.rrmeta",
    "Assets/Extrusions/StoneRockyWall.rrext.rrmeta",
    "Assets/Extrusions/WoodenFence01.rrext.rrmeta",
    "Assets/Extrusions/WoodenFence02.rrext.rrmeta",

    # Markings
    "Assets/Markings/ChevronRegion.rrpms.rrmeta",
    "Assets/Markings/ContinentalCrosswalk.rrcws.rrmeta",
    "Assets/Markings/CrosshatchRegion.rrpms.rrmeta",
    "Assets/Markings/Crosswalk.rrpms.rrmeta",
    "Assets/Markings/DashedCrosswalk.rrpms_rrx.rrmeta",
    "Assets/Markings/DashedDoubleWhite.rrlms.rrmeta",
    "Assets/Markings/DashedDoubleYellow.rrlms.rrmeta",
    "Assets/Markings/DashedShortSingleWhite.rrlms.rrmeta",
    "Assets/Markings/DashedShortSingleYellow.rrlms.rrmeta",
    "Assets/Markings/DashedSingleWhite.rrlms.rrmeta",
    "Assets/Markings/DashedSingleYellow.rrlms.rrmeta",
    "Assets/Markings/DashedSolidWhite.rrlms.rrmeta",
    "Assets/Markings/DashedSolidYellow.rrlms.rrmeta",
    "Assets/Markings/EmptyMaterial.rrmtl.rrmeta",
    "Assets/Markings/FreewayDashedSingleWhite.rrlms.rrmeta",
    "Assets/Markings/LadderCrosswalk.rrcws.rrmeta",
    "Assets/Markings/LaneMarking1.rrmtl.rrmeta",
    "Assets/Markings/LaneMarking2.rrmtl.rrmeta",
    "Assets/Markings/LaneMarking3.rrmtl.rrmeta",
    "Assets/Markings/LaneMarkingYellow1.rrmtl.rrmeta",
    "Assets/Markings/LaneMarkingYellow2.rrmtl.rrmeta",
    "Assets/Markings/LaneMarkingYellow3.rrmtl.rrmeta",
    "Assets/Markings/SimpleCrosswalk.rrcws.rrmeta",
    "Assets/Markings/SolidDoubleWhite.rrlms.rrmeta",
    "Assets/Markings/SolidDoubleYellow.rrlms.rrmeta",
    "Assets/Markings/SolidSingleWhite.rrlms.rrmeta",
    "Assets/Markings/SolidSingleYellow.rrlms.rrmeta",
    "Assets/Markings/SolidSingleYellowWide.rrlms.rrmeta",
    "Assets/Markings/StopLine.rrlms.rrmeta",
    "Assets/Markings/StripedRegion.rrpms.rrmeta",
    "Assets/Markings/StripedRegion_Yellow.rrpms.rrmeta",

    # Props/Construction
    "Assets/Props/Construction/Barricade01.fbx_rrx",
    "Assets/Props/Construction/Barricade01.fbx_rrx.rrmeta",
    "Assets/Props/Construction/Barricade02.fbx_rrx",
    "Assets/Props/Construction/Barricade02.fbx_rrx.rrmeta",
    "Assets/Props/Construction/ConstructionCart.fbx_rrx",
    "Assets/Props/Construction/ConstructionCart.fbx_rrx.rrmeta",
    "Assets/Props/Construction/Dumpster_Lg01.fbx_rrx",
    "Assets/Props/Construction/Dumpster_Lg01.fbx_rrx.rrmeta",
    "Assets/Props/Construction/Dumpster_Sm01.fbx_rrx",
    "Assets/Props/Construction/Dumpster_Sm01.fbx_rrx.rrmeta",
    "Assets/Props/Construction/FencePost01.fbx_rrx",
    "Assets/Props/Construction/FencePost01.fbx_rrx.rrmeta",
    "Assets/Props/Construction/Gantry.fbx_rrx",
    "Assets/Props/Construction/Gantry.fbx_rrx.rrmeta",
    "Assets/Props/Construction/Trashcan01.fbx_rrx",
    "Assets/Props/Construction/Trashcan01.fbx_rrx.rrmeta",

    # Props/ElectricPoles
    "Assets/Props/ElectricPoles/Arrester_Lg01.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Lg01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Lg02.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Lg02.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Lg03.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Lg03.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Lg04.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Lg04.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Lg05.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Lg05.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Lg06.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Lg06.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Med01.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Med01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Med02.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Med02.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Med03.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Med03.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Arrester_Sm01.fbx_rrx",
    "Assets/Props/ElectricPoles/Arrester_Sm01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Full_Lg.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Full_Lg.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Full_Med.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Full_Med.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Full_Sm.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Full_Sm.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Half_Med.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Half_Med.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Half_Sm.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleCrossarm_Half_Sm.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleUtilityPole_65ft.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleUtilityPole_65ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleUtility_Crossarm01.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleUtility_Crossarm01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleUtility_Crossarm02.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleUtility_Crossarm02.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/DoubleUtility_Support01.fbx_rrx",
    "Assets/Props/ElectricPoles/DoubleUtility_Support01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/ElectricalTower01_100ft.fbx_rrx",
    "Assets/Props/ElectricPoles/ElectricalTower01_100ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/ElectricalTower02_100ft.fbx_rrx",
    "Assets/Props/ElectricPoles/ElectricalTower02_100ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/ElectricalTower03_100ft.fbx_rrx",
    "Assets/Props/ElectricPoles/ElectricalTower03_100ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/ElectricalTower04_100ft.fbx_rrx",
    "Assets/Props/ElectricPoles/ElectricalTower04_100ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/ElectricalTower05_100ft.fbx_rrx",
    "Assets/Props/ElectricPoles/ElectricalTower05_100ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/ElectricalTower06_100ft.fbx_rrx",
    "Assets/Props/ElectricPoles/ElectricalTower06_100ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Fuse01.fbx_rrx",
    "Assets/Props/ElectricPoles/Fuse01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Fuse02.fbx_rrx",
    "Assets/Props/ElectricPoles/Fuse02.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/FuseBox.fbx_rrx",
    "Assets/Props/ElectricPoles/FuseBox.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Insulator01.fbx_rrx",
    "Assets/Props/ElectricPoles/Insulator01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/PoleStep.fbx_rrx",
    "Assets/Props/ElectricPoles/PoleStep.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Side_Insulator01.fbx_rrx",
    "Assets/Props/ElectricPoles/Side_Insulator01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/SingleCrossarm_Full_Lg.fbx_rrx",
    "Assets/Props/ElectricPoles/SingleCrossarm_Full_Lg.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/SingleCrossarm_Full_Med.fbx_rrx",
    "Assets/Props/ElectricPoles/SingleCrossarm_Full_Med.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/SingleCrossarm_Full_Sm.fbx_rrx",
    "Assets/Props/ElectricPoles/SingleCrossarm_Full_Sm.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/SingleCrossarm_Half_Med.fbx_rrx",
    "Assets/Props/ElectricPoles/SingleCrossarm_Half_Med.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/SingleCrossarm_Half_Sm.fbx_rrx",
    "Assets/Props/ElectricPoles/SingleCrossarm_Half_Sm.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Transformer01.fbx_rrx",
    "Assets/Props/ElectricPoles/Transformer01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/Transformer_Bundle01.fbx_rrx",
    "Assets/Props/ElectricPoles/Transformer_Bundle01.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/UtilityPole_30ft.fbx_rrx",
    "Assets/Props/ElectricPoles/UtilityPole_30ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/UtilityPole_40ft.fbx_rrx",
    "Assets/Props/ElectricPoles/UtilityPole_40ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/UtilityPole_50ft.fbx_rrx",
    "Assets/Props/ElectricPoles/UtilityPole_50ft.fbx_rrx.rrmeta",
    "Assets/Props/ElectricPoles/UtilityPole_60ft.fbx_rrx",
    "Assets/Props/ElectricPoles/UtilityPole_60ft.fbx_rrx.rrmeta",

    # Props/Misc
    "Assets/Props/Misc/Rock01.fbx_rrx",
    "Assets/Props/Misc/Rock01.fbx_rrx.rrmeta",
    "Assets/Props/Misc/Rock02.fbx_rrx",
    "Assets/Props/Misc/Rock02.fbx_rrx.rrmeta",
    "Assets/Props/Misc/Rock03.fbx_rrx",
    "Assets/Props/Misc/Rock03.fbx_rrx.rrmeta",
    "Assets/Props/Misc/Rock04.fbx_rrx",
    "Assets/Props/Misc/Rock04.fbx_rrx.rrmeta",
    "Assets/Props/Misc/Rocks.rrps_rrx.rrmeta",
    "Assets/Props/Misc/Wall.fbx_rrx",
    "Assets/Props/Misc/Wall.fbx_rrx.rrmeta",

    # Props/TrafficControl
    "Assets/Props/TrafficControl/ArrowBoard01.fbx_rrx",
    "Assets/Props/TrafficControl/ArrowBoard01.fbx_rrx.rrmeta",
    "Assets/Props/TrafficControl/ArrowBoard03.fbx_rrx",
    "Assets/Props/TrafficControl/ArrowBoard03.fbx_rrx.rrmeta",
    "Assets/Props/TrafficControl/Barricade01.fbx_rrx",
    "Assets/Props/TrafficControl/Barricade01.fbx_rrx.rrmeta",
    "Assets/Props/TrafficControl/Barricade02.fbx_rrx",
    "Assets/Props/TrafficControl/Barricade02.fbx_rrx.rrmeta",
    "Assets/Props/TrafficControl/BottDot01.fbx_rrx",
    "Assets/Props/TrafficControl/BottDot01.fbx_rrx.rrmeta",
    "Assets/Props/TrafficControl/BottDot02.fbx_rrx",
    "Assets/Props/TrafficControl/BottDot02.fbx_rrx.rrmeta",

    # Props/trees
    "Assets/Props/trees/Ash01.fbx_rrx",
    "Assets/Props/trees/Azalea01.fbx_rrx",
    "Assets/Props/trees/Beech01.fbx_rrx",
    "Assets/Props/trees/Birch01.fbx_rrx",
    "Assets/Props/trees/Bush_Lg01.fbx_rrx",
    "Assets/Props/trees/Bush_Med01.fbx_rrx",
    "Assets/Props/trees/Bush_Med02.fbx_rrx",
    "Assets/Props/trees/Bush_Med03.fbx_rrx",
    "Assets/Props/trees/Bush_Med04.fbx_rrx",
    "Assets/Props/trees/Bush_Med05.fbx_rrx",
    "Assets/Props/trees/Bush_Sm01.fbx",
    "Assets/Props/trees/Bush_Sm02.fbx_rrx",
    "Assets/Props/trees/Bush_Sm03.fbx_rrx",
    "Assets/Props/trees/Bush_Sm04.fbx_rrx",
    "Assets/Props/trees/Bush_Sm05.fbx_rrx",
    "Assets/Props/trees/Bush_Sm06.fbx_rrx",
    "Assets/Props/trees/CalPalm_Full_Lg01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Full_Lg02.fbx_rrx",
    "Assets/Props/trees/CalPalm_Full_Lg03.fbx_rrx",
    "Assets/Props/trees/CalPalm_Full_Lg_Curve01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Full_Med01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Full_Sm01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Lg01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Lg02.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Lg03.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Med01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Med_Curve01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Sm01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Half_Sm02.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Lg01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Lg02.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Lg03.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Med01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Med02.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Med_Curve01.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Med_Curve02.fbx_rrx",
    "Assets/Props/trees/CalPalm_Trim_Sm_Curve01.fbx_rrx",
    "Assets/Props/trees/Camphor01.fbx_rrx",
    "Assets/Props/trees/CoulPine_Lg01.fbx_rrx",
    "Assets/Props/trees/CoulPine_Lg02.fbx_rrx",
    "Assets/Props/trees/CoulPine_Lg03.fbx_rrx",
    "Assets/Props/trees/CoulPine_Lg04.fbx_rrx",
    "Assets/Props/trees/CoulPine_Med01.fbx_rrx",
    "Assets/Props/trees/CoulPine_Med02.fbx_rrx",
    "Assets/Props/trees/CoulPine_Med03.fbx_rrx",
    "Assets/Props/trees/CoulPine_Med04.fbx_rrx",
    "Assets/Props/trees/CoulPine_Med05.fbx_rrx",
    "Assets/Props/trees/CoulPine_Med06.fbx_rrx",
    "Assets/Props/trees/CoulPine_Sm01.fbx_rrx",
    "Assets/Props/trees/CoulPine_Sm02.fbx_rrx",
    "Assets/Props/trees/CoulPine_Sm03.fbx_rrx",
    "Assets/Props/trees/CoulPine_Sm04.fbx_rrx",
    "Assets/Props/trees/CoulPine_Sm05.fbx_rrx",
    "Assets/Props/trees/CoulPine_Sm06.fbx_rrx",
    "Assets/Props/trees/Cypress_Lg01.fbx_rrx",
    "Assets/Props/trees/Cypress_Med01.fbx_rrx",
    "Assets/Props/trees/Cypress_Sm01.fbx_rrx",
    "Assets/Props/trees/Elm01.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg01.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg02.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg03.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg04.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Lg05.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Med01.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Med02.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Med03.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Med04.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Sm01.fbx",
    "Assets/Props/trees/Eucalyptus_Sm02.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Sm03.fbx_rrx",
    "Assets/Props/trees/Eucalyptus_Sm04.fbx_rrx",
    "Assets/Props/trees/Gingko01.fbx_rrx",
    "Assets/Props/trees/GingkoFall.fbx_rrx",
    "Assets/Props/trees/Hydrangea01.fbx_rrx",
    "Assets/Props/trees/Maple01.fbx_rrx",
    "Assets/Props/trees/TridentMaple.fbx_rrx",
    "Assets/Props/trees/Yoshino_Cherry_Blooming.fbx_rrx",
    "Assets/Props/trees/Yoshino_Cherry_Leaves.fbx_rrx",
    "Assets/Props/trees/Zelkova01.fbx_rrx",

    # RoadStyles
    "Assets/RoadStyles/CountryRoad.rrrs.rrmeta",
    "Assets/RoadStyles/Freeway.rrrs.rrmeta",
    "Assets/RoadStyles/FreewayOneWay.rrrs.rrmeta",
    "Assets/RoadStyles/Highway.rrrs.rrmeta",
    "Assets/RoadStyles/HighwayPassing.rrrs.rrmeta",
    "Assets/RoadStyles/MainStreetCenterTurn.rrrs.rrmeta",
    "Assets/RoadStyles/MainStreetCenterTurnBike.rrrs.rrmeta",
    "Assets/RoadStyles/MainStreetMedian.rrrs.rrmeta",
    "Assets/RoadStyles/MainStreetMedianBike.rrrs.rrmeta",
    "Assets/RoadStyles/OneWay.rrrs.rrmeta",
    "Assets/RoadStyles/Ramp.rrrs.rrmeta",
    "Assets/RoadStyles/Residential.rrrs.rrmeta",
    "Assets/RoadStyles/ResidentialMarked.rrrs.rrmeta",
    "Assets/RoadStyles/Simple.rrrs.rrmeta",

    # Scene Templates
    "Assets/Scene Templates/3 Way Median.rrtemplate.rrmeta",
    "Assets/Scene Templates/3 Way Stop.rrtemplate.rrmeta",
    "Assets/Scene Templates/3 Way Through Stop.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Permitted.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Protected.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Roundabout 1.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Roundabout 2.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Roundabout 3.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Stop.rrtemplate.rrmeta",
    "Assets/Scene Templates/4 Way Yield.rrtemplate.rrmeta",
    "Assets/Scene Templates/90deg Turn 20m.rrtemplate.rrmeta",
    "Assets/Scene Templates/Bridge Crossing.rrtemplate.rrmeta",
    "Assets/Scene Templates/Freeway Bridge.rrtemplate.rrmeta",
    "Assets/Scene Templates/Freeway Interchange.rrtemplate.rrmeta",
    "Assets/Scene Templates/Freeway Offramps 1.rrtemplate.rrmeta",
    "Assets/Scene Templates/Straight 40m.rrtemplate.rrmeta",

    # Scene Templates/germany
    "Assets/Scene Templates/germany/3 Way Median.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/3 Way Stop.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/3 Way Through Stop.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Permitted.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Protected.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Roundabout 1.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Roundabout 2.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Roundabout 3.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Stop.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/4 Way Yield.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/90deg Turn 20m.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/Bridge Crossing.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/Freeway Bridge.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/Freeway Interchange.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/Freeway Offramps 1.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/germany/Straight 40m.rrtemplate_rrx.rrmeta",

    # Scene Templates/ParkingLot
    "Assets/Scene Templates/ParkingLot/InnerParking_01.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/InnerParking_02.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/InnerParking_03.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideCorner_01.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideCorner_02.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideExit_01.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideExit_02.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideExit_03.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideParking_01.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideParking_02.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/SideParking_03.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/ParkingLot/TrafficIsland.rrtemplate_rrx.rrmeta",

    # Scene Templates/UK
    "Assets/Scene Templates/UK/3 Way Stop.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/3 Way Through Stop.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Permitted.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Protected.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Roundabout 1.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Roundabout 2.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Roundabout 3.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Stop.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/4 Way Yield.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/90deg Turn 20m.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/Bridge Crossing.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/Freeway Bridge.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/Freeway Interchange.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/Freeway Offramps 1.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/Straight 40m.rrtemplate_rrx.rrmeta",
    "Assets/Scene Templates/UK/Three Way Median.rrtemplate_rrx.rrmeta",

    # Signs/UK (sample)
    "Assets/Signs/UK/Sign_322.1A.svg_rrx",
    "Assets/Signs/UK/Sign_400yds.svg_rrx",
    "Assets/Signs/UK/Sign_501.svg_rrx",
    "Assets/Signs/UK/Sign_504.1_01.svg_rrx",
    "Assets/Signs/UK/Sign_504.1_02.svg_rrx",
    "Assets/Signs/UK/Sign_504.1_03.svg_rrx",
    "Assets/Signs/UK/Sign_670V20.svg_rrx",
    "Assets/Signs/UK/Sign_670V30.svg_rrx",
    "Assets/Signs/UK/Sign_670V40.svg_rrx",
    "Assets/Signs/UK/Sign_670V50.svg_rrx",
    "Assets/Signs/UK/Sign_670V60.svg_rrx",
    "Assets/Signs/UK/Sign_670V70.svg_rrx",
    "Assets/Signs/UK/Sign_AverageSpeedCheck.svg_rrx",
    "Assets/Signs/UK/Sign_BikeLaneStart.svg_rrx",
    "Assets/Signs/UK/Sign_BusLane.svg_rrx",
    "Assets/Signs/UK/Sign_BusStop.svg_rrx",
    "Assets/Signs/UK/Sign_DisabledParking.svg_rrx",
    "Assets/Signs/UK/Sign_End.svg_rrx",
    "Assets/Signs/UK/Sign_KeepClear.svg_rrx",
    "Assets/Signs/UK/Sign_NoStopping-164.svg_rrx",
    "Assets/Signs/UK/Sign_Roundabout.svg_rrx",
    "Assets/Signs/UK/Sign_STOP.svg",

    # Stencils
    "Assets/Stencils/Stencil_10_Stretched.svg_rrx",
    "Assets/Stencils/Stencil_15_Stretched.svg_rrx",
    "Assets/Stencils/Stencil_20_Stretched.svg_rrx",
    "Assets/Stencils/Stencil_25_Stretched.svg_rrx",
    "Assets/Stencils/Stencil_30_Stretched.svg_rrx",
    "Assets/Stencils/Stencil_AHEAD.svg_rrx",
    "Assets/Stencils/Stencil_ArrowType1Long.svg_rrx",
    "Assets/Stencils/Stencil_ArrowType1Medium.svg_rrx",
    "Assets/Stencils/Stencil_ArrowType1Short.svg_rrx",
    "Assets/Stencils/Stencil_Bicycle1.svg_rrx",
    "Assets/Stencils/Stencil_BIKE.svg_rrx",
    "Assets/Stencils/Stencil_BUS.svg_rrx",
    "Assets/Stencils/Stencil_Disabled.svg_rrx",
    "Assets/Stencils/Stencil_PedCrossing.svg_rrx",
    "Assets/Stencils/Stencil_STOP.svg",
    "Assets/Stencils/Stencil_Yield.svg_rrx",

    # Stencils/UK
    "Assets/Stencils/UK/Stencil_AheadOnly.svg_rrx",
    "Assets/Stencils/UK/Stencil_Bike.svg_rrx",
    "Assets/Stencils/UK/Stencil_BusLane.svg_rrx",
    "Assets/Stencils/UK/Stencil_BusOnly.svg_rrx",
    "Assets/Stencils/UK/Stencil_BusStop.svg_rrx",
    "Assets/Stencils/UK/Stencil_GiveWay.svg_rrx",
    "Assets/Stencils/UK/Stencil_KeepClear.svg_rrx",
    "Assets/Stencils/UK/Stencil_LeftOnly.svg_rrx",
    "Assets/Stencils/UK/Stencil_RightOnly.svg_rrx",
    "Assets/Stencils/UK/Stencil_SchoolKeepClear.svg_rrx",
    "Assets/Stencils/UK/Stencil_Slow.svg_rrx",
    "Assets/Stencils/UK/Stencil_SpeedLimit_30.svg_rrx",
    "Assets/Stencils/UK/Stencil_SpeedLimit_40.svg_rrx",
    "Assets/Stencils/UK/Stencil_Stop.svg_rrx",
    "Assets/Stencils/UK/Stencil_TurnLeft.svg_rrx",
    "Assets/Stencils/UK/Stencil_TurnRight.svg_rrx",

    # Vehicles
    "Assets/Vehicles/Ambulance.fbx_rrx",
    "Assets/Vehicles/Backhoe.fbx_rrx",
    "Assets/Vehicles/CementTruck.fbx_rrx",
    "Assets/Vehicles/CompactCar.fbx_rrx",
    "Assets/Vehicles/DeliveryVan.fbx_rrx",
    "Assets/Vehicles/GarbageTruck.fbx_rrx",
    "Assets/Vehicles/PickupTruck.fbx_rrx",
    "Assets/Vehicles/SchoolBus.fbx_rrx",
    "Assets/Vehicles/Sedan.fbx",
    "Assets/Vehicles/SemiTruck.fbx_rrx",
    "Assets/Vehicles/SemiTruck_Trailer01.fbx_rrx",
    "Assets/Vehicles/SemiTruck_Trailer02.fbx_rrx",
    "Assets/Vehicles/SemiTruck_Trailer03.fbx_rrx",
    "Assets/Vehicles/SemiTruck_Trailer04.fbx_rrx",
    "Assets/Vehicles/Suv.fbx_rrx",
    "Assets/Vehicles/UtilityTruck.fbx_rrx",
    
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

# ---------------------------------------------------------------------------
# MATLAB engine bootstrap
# ---------------------------------------------------------------------------

def get_matlab_engine() -> matlab.engine.MatlabEngine:
    """
    Lazily attach to or start a MATLAB engine, and add your library path.
    """
    global _ENGINE
    if _ENGINE is not None:
        return _ENGINE

    # 1) Try to connect to a shared engine started from MATLAB:
    #    >> matlab.engine.shareEngine('RRSession')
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
            # Not critical if sharing fails
            pass

    # Ensure your MATLAB folder (with all .m files) is on the path
    _ENGINE.addpath(MATLAB_LIB_PATH, nargout=0)
    return _ENGINE


def get_rr_app(eng: matlab.engine.MatlabEngine, rr_proj: str):
    """
    Get a RoadRunner application object for a given project folder.

    Behavior:
    - Pehle try karega existing RoadRunner se attach hone ka (roadrunner.connect()).
    - Agar koi instance nahi mila, tab naya instance launch karega (roadrunner(rr_proj)).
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

# ---------------------------------------------------------------------------
# MCP Resources: RoadRunner assets
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# TOOL 1: generateRoadsHdMap
# ---------------------------------------------------------------------------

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
        RoadRunner project folder path (from user/LLM).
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

# ---------------------------------------------------------------------------
# TOOL 2: generateStaticScene
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# TOOL 3: importOsmToRoadRunner
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# TOOL 4: addActorOnLane
# ---------------------------------------------------------------------------

# @app.tool()
# def add_actor_on_lane(
#     rr_proj: str,
#     scene_name: str,
#     scenario_name: str,
# ) -> str:
#     """
#     Wraps MATLAB addActorOnLane.m

#     Uses the latest RRHD in your stack, picks a forward driving lane,
#     spawns a vehicle on that lane, builds a route and simulates.

#     Parameters
#     ----------
#     rr_proj : str
#         RoadRunner project folder.
#     scene_name : str
#         Scene (.rrscene) to open / use.
#     scenario_name : str
#         Scenario (.rrscenario) filename to save & simulate.

#     Returns
#     -------
#     str
#         Status message.
#     """
#     eng = get_matlab_engine()
#     rrApp = get_rr_app(eng, rr_proj)

#     eng.eval("disp('>>> FastMCP: addActorOnLane called');", nargout=0)

#     eng.addActorOnLane(
#         rrApp,
#         rr_proj,
#         scene_name,
#         scenario_name,
#         nargout=0,
#     )

#     return f"OK: addActorOnLane finished. Scenario saved as '{scenario_name}'."

# ---------------------------------------------------------------------------
# TOOL 5: runVehicleOnLatestRrhd
# ---------------------------------------------------------------------------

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

# ---------------------------------------------------------------------------
# TOOL 6: undoLastScene
# ---------------------------------------------------------------------------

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



# ---------------------------------------------------------------------------
# TOOL 7: spawnVehiclesOnLane
# ---------------------------------------------------------------------------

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
        * If rows < num_vehicles -> remaining vehicles auto-placed on lane.
        * If rows == num_vehicles -> all from given coordinates.
        * If rows > num_vehicles -> error.
    - If spawn_positions is None or empty:
        * All vehicles are auto-placed along the lane.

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



# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run()
