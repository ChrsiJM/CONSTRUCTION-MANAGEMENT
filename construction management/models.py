# models.py - COMPLETE PROFESSIONAL Kenyan Construction Estimator
# Based on actual 2026 market rates and practices in Kenya

from database import db
from datetime import datetime, timedelta
import math


class KenyanConstructionEstimator:
    """
    Kenyan construction estimation logic with REALISTIC 2026 rates
    Supports multiple construction types
    Based on actual market prices in Kenya
    """

    # Construction Types
    CONSTRUCTION_TYPES = {
        'stone': {
            'name': 'Stone Masonry',
            'description': 'Traditional stone wall construction',
            'wall_thickness': 0.15,
            'wall_u_value': 'Good thermal mass',
            'maintenance': 'Low',
            'durability': '50+ years',
            'cost_factor': 1.0,
            'speed_factor': 1.0
        },
        'timber': {
            'name': 'Timber Frame',
            'description': 'Modern timber frame construction',
            'wall_thickness': 0.1,
            'wall_u_value': 'Excellent insulation',
            'maintenance': 'Moderate (treatment required)',
            'durability': '30+ years with treatment',
            'cost_factor': 0.85,
            'speed_factor': 0.7
        },
        'steel': {
            'name': 'Steel Frame',
            'description': 'Light gauge steel frame',
            'wall_thickness': 0.1,
            'wall_u_value': 'Good with insulation',
            'maintenance': 'Low',
            'durability': '50+ years',
            'cost_factor': 1.2,
            'speed_factor': 0.6
        },
        'container': {
            'name': 'Shipping Container',
            'description': 'Modified shipping containers',
            'wall_thickness': 0.05,
            'wall_u_value': 'Poor (needs insulation)',
            'maintenance': 'Moderate',
            'durability': '25+ years',
            'cost_factor': 0.7,
            'speed_factor': 0.4
        },
        'rammed_earth': {
            'name': 'Rammed Earth',
            'description': 'Compressed earth blocks',
            'wall_thickness': 0.3,
            'wall_u_value': 'Excellent thermal mass',
            'maintenance': 'Moderate',
            'durability': '100+ years',
            'cost_factor': 0.9,
            'speed_factor': 1.3
        }
    }

    # Building type characteristics (2026 standards)
    BUILDING_TYPES = {
        'Bungalow': {
            'foundation_depth': 0.6,
            'steel_type': 'D12',
            'stone_size': '6x9',
            'roofing_type': 'Mabati 30 gauge',
            'wall_thickness': 0.15,
            'duration_factor': 1.0,
            'wall_height': 2.7,
            'slab_thickness': 0.15,
            'max_floors': 1,
            'allowed_constructions': ['stone', 'timber', 'steel', 'container', 'rammed_earth']
        },
        'Maisonette': {
            'foundation_depth': 1.0,
            'steel_type': 'D16',
            'stone_size': '6x9',
            'roofing_type': 'Mabati 28 gauge',
            'wall_thickness': 0.15,
            'duration_factor': 1.3,
            'wall_height': 2.7,
            'slab_thickness': 0.175,
            'max_floors': 2,
            'allowed_constructions': ['stone', 'steel']
        },
        'Mansion': {
            'foundation_depth': 1.2,
            'steel_type': 'D16',
            'stone_size': '9x9',
            'roofing_type': 'Decra',
            'wall_thickness': 0.2,
            'duration_factor': 2.0,
            'wall_height': 3.0,
            'slab_thickness': 0.2,
            'max_floors': 2,
            'allowed_constructions': ['stone', 'steel']
        },
        'Residential Flat': {
            'foundation_depth': 1.0,
            'steel_type': 'D16',
            'stone_size': '6x9',
            'roofing_type': 'Mabati 28 gauge',
            'wall_thickness': 0.15,
            'duration_factor': 1.5,
            'wall_height': 2.7,
            'slab_thickness': 0.175,
            'max_floors': 4,
            'allowed_constructions': ['stone', 'steel']
        },
        'Commercial Building': {
            'foundation_depth': 1.5,
            'steel_type': 'D20',
            'stone_size': '9x9',
            'roofing_type': 'Box profile',
            'wall_thickness': 0.2,
            'duration_factor': 1.8,
            'wall_height': 3.0,
            'slab_thickness': 0.25,
            'max_floors': 6,
            'allowed_constructions': ['stone', 'steel']
        },
        'Bedsitter Units': {
            'foundation_depth': 0.6,
            'steel_type': 'D12',
            'stone_size': '6x9',
            'roofing_type': 'Mabati 30 gauge',
            'wall_thickness': 0.15,
            'duration_factor': 0.8,
            'wall_height': 2.7,
            'slab_thickness': 0.15,
            'max_floors': 2,
            'allowed_constructions': ['stone', 'timber', 'container']
        },
        'Timber Cabin': {
            'foundation_depth': 0.5,
            'steel_type': 'D10',
            'stone_size': 'N/A',
            'roofing_type': 'Mabati 30 gauge',
            'wall_thickness': 0.1,
            'duration_factor': 0.6,
            'wall_height': 2.4,
            'slab_thickness': 0.1,
            'max_floors': 1,
            'allowed_constructions': ['timber']
        },
        'Container Home': {
            'foundation_depth': 0.4,
            'steel_type': 'D10',
            'stone_size': 'N/A',
            'roofing_type': 'Mabati 30 gauge',
            'wall_thickness': 0.05,
            'duration_factor': 0.5,
            'wall_height': 2.4,
            'slab_thickness': 0.1,
            'max_floors': 2,
            'allowed_constructions': ['container']
        },
        'Rental Apartments': {
            'foundation_depth': 1.2,
            'steel_type': 'D16',
            'stone_size': '9x9',
            'roofing_type': 'Mabati 28 gauge',
            'wall_thickness': 0.15,
            'duration_factor': 1.6,
            'wall_height': 2.7,
            'slab_thickness': 0.2,
            'max_floors': 4,
            'allowed_constructions': ['stone', 'steel']
        },
        'Warehouse': {
            'foundation_depth': 0.8,
            'steel_type': 'D16',
            'stone_size': '9x9',
            'roofing_type': 'Box profile',
            'wall_thickness': 0.15,
            'duration_factor': 1.2,
            'wall_height': 4.0,
            'slab_thickness': 0.15,
            'max_floors': 1,
            'allowed_constructions': ['stone', 'steel']
        }
    }

    # Kenyan stone types and prices (REALISTIC 2026 prices)
    STONE_TYPES = {
        'Hand cut quarry': {
            'size': 'Irregular (approx 6"x9"x9")',
            'price_per_piece': 30,
            'use': 'Foundation, Walling',
            'description': 'Traditional hand-cut quarry stones',
            'coverage_per_m2': 45
        },
        'Machine cut 6x9': {
            'size': '6" x 9" x 9"',
            'price_per_piece': 35,
            'use': 'Foundation, Walling',
            'description': 'Machine cut stones for walls',
            'coverage_per_m2': 45
        },
        'Machine cut 9x9': {
            'size': '9" x 9" x 9"',
            'price_per_piece': 48,
            'use': 'Foundation, Corners',
            'description': 'Larger stones for stronger walls',
            'coverage_per_m2': 25
        }
    }

    # Kenyan cement types (REALISTIC 2026 prices)
    CEMENT_TYPES = {
        'Bamburi': {
            'price_per_bag': 780,
            'description': 'Bamburi Cement - Most trusted brand',
            'bags_per_m3_concrete': 6
        },
        'Savannah': {
            'price_per_bag': 750,
            'description': 'Savannah Cement - Good quality',
            'bags_per_m3_concrete': 6
        },
        'National': {
            'price_per_bag': 730,
            'description': 'National Cement - Budget friendly',
            'bags_per_m3_concrete': 6
        },
        'East African Portland': {
            'price_per_bag': 760,
            'description': 'East African Portland',
            'bags_per_m3_concrete': 6
        }
    }

    # Kenyan sand types - 8 TON LORRY PRICES
    SAND_TYPES = {
        'River sand': {
            'price_per_lorry': 9000,
            'description': 'River sand - Best for concrete and plaster',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        },
        'Quarry dust (vumbi)': {
            'price_per_lorry': 7500,
            'description': 'Quarry dust/Vumbi - Used in foundation hardcore',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        },
        'Building sand': {
            'price_per_lorry': 8000,
            'description': 'Building sand - General purpose',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        },
        'Plaster sand': {
            'price_per_lorry': 9500,
            'description': 'Plaster sand - Fine, for plastering',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        }
    }

    # Ballast types - 8 TON LORRY PRICES
    BALLAST_TYPES = {
        '3/4" ballast': {
            'price_per_lorry': 10000,
            'description': '3/4 inch ballast - Standard for concrete',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        },
        '1/2" ballast': {
            'price_per_lorry': 10500,
            'description': '1/2 inch ballast - For thinner slabs',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        }
    }

    # Hardcore materials - 8 TON LORRY
    HARDCORE_TYPES = {
        'Quarry dust (vumbi)': {
            'price_per_lorry': 7500,
            'description': 'Quarry dust/Vumbi - For foundation hardcore',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        },
        'Hardcore stones': {
            'price_per_lorry': 8500,
            'description': 'Broken stones - For foundation base',
            'lorry_capacity_tons': 8,
            'lorry_volume_m3': 2.5
        }
    }

    # Steel types
    STEEL_TYPES = {
        'D10 (KS 95)': {
            'size_mm': 10,
            'price_per_12m_bar': 1000,
            'description': '10mm steel bars - For light reinforcement',
            'weight_per_meter_kg': 0.617
        },
        'D12 (KS 95)': {
            'size_mm': 12,
            'price_per_12m_bar': 1200,
            'description': '12mm steel bars - Standard for residential',
            'weight_per_meter_kg': 0.888
        },
        'D16 (KS 95)': {
            'size_mm': 16,
            'price_per_12m_bar': 2200,
            'description': '16mm steel bars - For heavy foundations',
            'weight_per_meter_kg': 1.58
        },
        'D20 (KS 95)': {
            'size_mm': 20,
            'price_per_12m_bar': 3300,
            'description': '20mm steel bars - For commercial buildings',
            'weight_per_meter_kg': 2.47
        }
    }

    # Roofing types
    ROOFING_TYPES = {
        'Mabati 30 gauge': {
            'price_per_sheet': 800,
            'sheet_coverage_m2': 2.5,
            'description': '30 gauge mabati - Standard residential'
        },
        'Mabati 28 gauge': {
            'price_per_sheet': 1000,
            'sheet_coverage_m2': 2.5,
            'description': '28 gauge mabati - Heavier, more durable'
        },
        'Box profile': {
            'price_per_sheet': 1150,
            'sheet_coverage_m2': 2.5,
            'description': 'Box profile - Modern look, stronger'
        },
        'Roman profile': {
            'price_per_sheet': 1100,
            'sheet_coverage_m2': 2.5,
            'description': 'Roman profile - Decorative tiles look'
        },
        'Decra tiles': {
            'price_per_m2': 1700,
            'description': 'Decra roofing tiles - Premium stone-coated steel'
        }
    }

    # Timber types
    TIMBER_TYPES = {
        'Softwood (Cypress/Pine)': {
            'price_per_m3': 34000,
            'description': 'Softwood timber - For roofing, framing'
        },
        'Hardwood (Mahogany/Oak)': {
            'price_per_m3': 53000,
            'description': 'Hardwood timber - For doors, furniture'
        },
        'Treated Timber': {
            'price_per_m3': 38000,
            'description': 'Pressure-treated timber - For ground contact'
        }
    }

    # Steel Frame materials
    STEEL_FRAME_TYPES = {
        'Light Gauge Steel': {
            'price_per_kg': 180,
            'description': 'Light gauge galvanized steel frame'
        },
        'Hot Rolled Sections': {
            'price_per_kg': 160,
            'description': 'Hot rolled steel sections'
        }
    }

    # Container prices
    CONTAINER_TYPES = {
        '20ft Standard': {
            'price_per_unit': 180000,
            'dimensions': '20ft × 8ft × 8.5ft',
            'area_m2': 14.9
        },
        '40ft Standard': {
            'price_per_unit': 280000,
            'dimensions': '40ft × 8ft × 8.5ft',
            'area_m2': 29.7
        },
        '40ft High Cube': {
            'price_per_unit': 320000,
            'dimensions': '40ft × 8ft × 9.5ft',
            'area_m2': 29.7
        }
    }

    # Rammed Earth materials
    RAMMED_EARTH_TYPES = {
        'Stabilized Earth': {
            'price_per_m3': 8500,
            'description': 'Stabilized with 5% cement'
        },
        'Natural Earth': {
            'price_per_m3': 4500,
            'description': 'Natural earth from site (if suitable)'
        }
    }

    # Paint types
    PAINT_TYPES = {
        'Premium Acrylic Emulsion': {
            'price_per_5l_tin': 3000,
            'coverage_per_tin_m2': 30,
            'description': 'Premium interior/exterior paint, 2 coats'
        },
        'Standard Emulsion': {
            'price_per_5l_tin': 2200,
            'coverage_per_tin_m2': 30,
            'description': 'Standard quality paint, 2 coats'
        },
        'Weather Guard Exterior': {
            'price_per_5l_tin': 3800,
            'coverage_per_tin_m2': 25,
            'description': 'Exterior weather-resistant paint'
        },
        'Oil Based Paint': {
            'price_per_5l_tin': 3500,
            'coverage_per_tin_m2': 35,
            'description': 'For doors, windows, metal work'
        },
        'Primer': {
            'price_per_5l_tin': 2500,
            'coverage_per_tin_m2': 40,
            'description': 'Undercoat for all surfaces'
        }
    }

    # Plumbing materials
    PLUMBING_MATERIALS = {
        'PVC Pipes 1/2"': {
            'price_per_6m_length': 450,
            'description': 'Cold water supply'
        },
        'PVC Pipes 3/4"': {
            'price_per_6m_length': 550,
            'description': 'Main water supply'
        },
        'PVC Pipes 2"': {
            'price_per_6m_length': 800,
            'description': 'Waste pipe'
        },
        'Water Closet (WC)': {
            'price_per_unit': 4500,
            'description': 'Basic toilet suite'
        },
        'Wash Basin': {
            'price_per_unit': 2800,
            'description': 'Ceramic wash basin'
        },
        'Kitchen Sink': {
            'price_per_unit': 3500,
            'description': 'Stainless steel sink'
        },
        'Shower Set': {
            'price_per_unit': 3200,
            'description': 'Complete shower fixture'
        },
        'Water Tank 1000L': {
            'price_per_unit': 8500,
            'description': 'Plastic water tank'
        },
        'Fittings & Accessories': {
            'price_per_point': 1500,
            'description': 'Elbows, tees, valves, etc.'
        }
    }

    # Electrical materials
    ELECTRICAL_MATERIALS = {
        'PVC Conduit 20mm': {
            'price_per_3m_length': 180,
            'description': 'Concealed wiring conduit'
        },
        'Copper Wire 1.5mm': {
            'price_per_roll_90m': 3200,
            'description': 'Lighting circuit wire'
        },
        'Copper Wire 2.5mm': {
            'price_per_roll_90m': 4500,
            'description': 'Socket outlet wire'
        },
        'Copper Wire 4mm': {
            'price_per_roll_90m': 6800,
            'description': 'Water heater/AC wire'
        },
        'Light Switch': {
            'price_per_unit': 250,
            'description': 'Single gang switch'
        },
        'Socket Outlet': {
            'price_per_unit': 350,
            'description': '13A socket with switch'
        },
        'Ceiling Rose': {
            'price_per_unit': 180,
            'description': 'Light fitting point'
        },
        'Distribution Board': {
            'price_per_unit': 3500,
            'description': '6-way DB with MCBs'
        },
        'LED Light Fitting': {
            'price_per_unit': 800,
            'description': '12W LED batten'
        }
    }

    # Flooring materials
    FLOORING_MATERIALS = {
        'Ceramic Tiles 600x600': {
            'price_per_m2': 950,
            'description': 'Standard floor tiles'
        },
        'Porcelain Tiles 600x600': {
            'price_per_m2': 1450,
            'description': 'Premium floor tiles'
        },
        'Vinyl Flooring': {
            'price_per_m2': 750,
            'description': 'Budget-friendly option'
        },
        'Tile Adhesive': {
            'price_per_25kg_bag': 650,
            'coverage_m2_per_bag': 5,
            'description': 'For fixing tiles'
        },
        'Tile Grout': {
            'price_per_5kg_bag': 450,
            'coverage_m2_per_bag': 20,
            'description': 'For filling joints'
        },
        'Cement for Screed': {
            'price_per_bag': 780,
            'description': 'For floor leveling'
        },
        'Sand for Screed': {
            'price_per_lorry': 9000,
            'description': 'Building sand'
        }
    }

    # Finishes materials (doors, windows)
    FINISHES_MATERIALS = {
        'Hardwood Door - Panel': {
            'price_per_unit': 7500,
            'description': 'Interior panel door'
        },
        'Hardwood Door - Flush': {
            'price_per_unit': 6500,
            'description': 'Interior flush door'
        },
        'External Door - Metal': {
            'price_per_unit': 12000,
            'description': 'Security door'
        },
        'Aluminium Window - Sliding': {
            'price_per_m2': 6000,
            'description': 'Sliding window with glass'
        },
        'Aluminium Window - Casement': {
            'price_per_m2': 6500,
            'description': 'Casement window'
        },
        'Door Lock Set': {
            'price_per_unit': 1200,
            'description': 'Complete lock set'
        },
        'Door Handle': {
            'price_per_unit': 600,
            'description': 'Pair of handles'
        },
        'Hinges': {
            'price_per_pair': 300,
            'description': 'Door hinges'
        },
        'Window Stays': {
            'price_per_unit': 400,
            'description': 'Window stays and fasteners'
        }
    }

    # Labour rates (2026) - KES per day
    LABOUR_RATES = {
        # Site Management
        'site_foreman': 2000,
        'site_clerk': 1500,
        'foreman': 1800,

        # Masonry works
        'master_mason': 1800,
        'mason': 1400,
        'mason_assistant': 1100,

        # Carpentry and Timber
        'carpenter': 1500,
        'carpenter_assistant': 1100,
        'finish_carpenter': 1600,
        'timber_framer': 1500,
        'roof_carpenter': 1600,

        # Steel works
        'steel_fabricator': 1600,
        'steel_fixer': 1600,
        'steel_fixer_assistant': 1200,
        'steel_erector': 1700,
        'welder': 1800,

        # Plumbing
        'plumber': 1700,
        'plumber_assistant': 1200,

        # Electrical
        'electrician': 1700,
        'electrician_assistant': 1200,

        # Finishing trades
        'painter': 1200,
        'painter_assistant': 900,
        'tiler': 1500,
        'tiler_assistant': 1100,
        'plasterer': 1400,
        'plasterer_assistant': 1000,

        # Specialized
        'container_fabricator': 1800,
        'rammed_earth_specialist': 1500,

        # General labour
        'general_labourer': 700,
        'skilled_labourer': 900,
        'labourer': 700,
        'excavator': 700,
        'concrete_mixer': 700,
        'concrete_worker': 700,
        'concrete_labourer': 700,
        'material_carrier': 600,
        'carrier': 600,
        'water_carrier': 600,
        'helper': 600,
        'assistant': 600,
    }

    # Stage durations in days
    STAGE_DURATIONS = {
        'Site Preparation': 5,
        'Foundation': 14,
        'Slab': 7,
        'Wall Construction': 21,
        'Lintel': 5,
        'Roofing': 14,
        'Plumbing': 7,
        'Electrical': 7,
        'Flooring': 7,
        'Plastering': 14,
        'Painting': 7,
        'Finishes': 10
    }

    @staticmethod
    def get_all_stages():
        """Return list of all construction stages"""
        return [
            'Site Preparation', 'Foundation', 'Slab', 'Wall Construction', 'Lintel',
            'Roofing', 'Plumbing', 'Electrical', 'Flooring', 'Plastering',
            'Painting', 'Finishes'
        ]

    @staticmethod
    def estimate_stage_cost(project, stage_name, construction_type='stone',
                            stone_type=None, cement_type='Bamburi',
                            sand_type='River sand', ballast_type='3/4" ballast',
                            steel_quality='KS 95', roofing_type=None,
                            paint_type=None, container_type=None):
        """Estimate cost for a specific construction stage"""
        floor_area = project.floor_area()
        perimeter = 2 * (project.length + project.width)

        result = {
            'stage_name': stage_name,
            'construction_type': construction_type,
            'construction_name': KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['name'],
            'project_details': {
                'building_type': project.building_type,
                'dimensions': f"{project.length}m L x {project.width}m W x {project.floors} floors",
                'floor_area': round(floor_area, 1),
                'perimeter': round(perimeter, 1)
            },
            'requirements': {},
            'materials': [],
            'material_calculations': [],
            'material_cost': 0,
            'labour': {},
            'labour_calculations': [],
            'labour_cost': 0,
            'subtotal': 0,
            'contingency': 0,
            'total_cost': 0,
            'duration_days': 0,
            'calculation_summary': []
        }

        # Route to appropriate calculation based on stage and construction type
        if stage_name == 'Foundation':
            stage_result = KenyanConstructionEstimator.calculate_foundation(
                project, construction_type, stone_type, cement_type, sand_type, ballast_type, steel_quality
            )
            result.update(stage_result)

        elif stage_name == 'Wall Construction':
            stage_result = KenyanConstructionEstimator.calculate_walls(
                project, construction_type, stone_type, cement_type, sand_type
            )
            result.update(stage_result)

        elif stage_name == 'Slab':
            stage_result = KenyanConstructionEstimator.calculate_slab(
                project, construction_type, cement_type, sand_type, ballast_type, steel_quality
            )
            result.update(stage_result)

        elif stage_name == 'Roofing':
            stage_result = KenyanConstructionEstimator.calculate_roofing(
                project, construction_type, roofing_type
            )
            result.update(stage_result)

        elif stage_name == 'Site Preparation':
            stage_result = KenyanConstructionEstimator.calculate_site_preparation(project)
            result.update(stage_result)

        elif stage_name == 'Lintel':
            stage_result = KenyanConstructionEstimator.calculate_lintel(project, construction_type)
            result.update(stage_result)

        elif stage_name == 'Plumbing':
            stage_result = KenyanConstructionEstimator.calculate_plumbing(project, construction_type)
            result.update(stage_result)

        elif stage_name == 'Electrical':
            stage_result = KenyanConstructionEstimator.calculate_electrical(project, construction_type)
            result.update(stage_result)

        elif stage_name == 'Flooring':
            stage_result = KenyanConstructionEstimator.calculate_flooring(project, construction_type)
            result.update(stage_result)

        elif stage_name == 'Plastering':
            stage_result = KenyanConstructionEstimator.calculate_plastering(project, construction_type)
            result.update(stage_result)

        elif stage_name == 'Painting':
            stage_result = KenyanConstructionEstimator.calculate_painting(project, construction_type, paint_type)
            result.update(stage_result)

        elif stage_name == 'Finishes':
            stage_result = KenyanConstructionEstimator.calculate_finishes(project, construction_type)
            result.update(stage_result)

        # Calculate totals
        result['subtotal'] = result['material_cost'] + result['labour_cost']
        result['contingency'] = round(result['subtotal'] * 0.1)
        result['total_cost'] = result['subtotal'] + result['contingency']

        result['calculation_summary'] = [
            {
                'step': 'Materials Cost',
                'formula': f"KES {result['material_cost']:,.0f}",
                'result': f"KES {result['material_cost']:,.0f}"
            },
            {
                'step': 'Labour Cost',
                'formula': f"KES {result['labour_cost']:,.0f}",
                'result': f"KES {result['labour_cost']:,.0f}"
            },
            {
                'step': 'Subtotal',
                'formula': f"Materials + Labour",
                'result': f"KES {result['subtotal']:,.0f}"
            },
            {
                'step': 'Contingency (10%)',
                'formula': f"10% of KES {result['subtotal']:,.0f}",
                'result': f"KES {result['contingency']:,.0f}"
            },
            {
                'step': 'Total Stage Cost',
                'formula': f"Subtotal + Contingency",
                'result': f"KES {result['total_cost']:,.0f}"
            }
        ]

        return result

    @staticmethod
    def calculate_foundation(project, construction_type='stone', stone_type=None,
                             cement_type='Bamburi', sand_type='River sand',
                             ballast_type='3/4" ballast', steel_quality='KS 95'):
        """Foundation calculation with REALISTIC material ratios"""
        building = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {})

        # Adjust foundation based on construction type
        if construction_type == 'container':
            depth = 0.4
            width = 0.3
        elif construction_type == 'timber':
            depth = 0.5
            width = 0.4
        elif construction_type == 'steel':
            depth = 0.7
            width = 0.45
        elif construction_type == 'rammed_earth':
            depth = 0.7
            width = 0.6
        else:  # stone
            depth = building.get('foundation_depth', 0.6)
            width = 0.45

        perimeter = 2 * (project.length + project.width)
        steel_type = building.get('steel_type', 'D12')
        wall_height_above = 0.6

        # REQUIREMENTS
        requirements = {
            'stage': 'Foundation',
            'construction_type': KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['name'],
            'foundation_depth': f"{depth} meters",
            'foundation_width': f"{width} meters",
            'total_perimeter': f"{perimeter:.1f} meters",
            'concrete_mix': "1:2:4 (cement:sand:ballast)",
            'lorry_size': "8-ton lorries (2.5m³ capacity)"
        }

        # Volumes
        concrete_volume = perimeter * depth * width
        hardcore_volume = perimeter * 0.15 * width
        hardcore_lorries = max(1, math.ceil(hardcore_volume / 2.5))

        materials = []
        material_cost = 0
        material_calculations = []

        # STONES (only for stone construction)
        if construction_type == 'stone':
            foundation_wall_area = perimeter * wall_height_above
            stones_per_m2 = 45
            stones_needed = math.ceil(foundation_wall_area * stones_per_m2)
            stone_price = KenyanConstructionEstimator.STONE_TYPES.get(stone_type or 'Machine cut 6x9', {}).get(
                'price_per_piece', 35)
            stone_total = stones_needed * stone_price
            materials.append({
                'name': f'{stone_type or "Machine cut"} Stones',
                'quantity': stones_needed,
                'unit': 'pieces',
                'unit_price': stone_price,
                'total': stone_total
            })
            material_cost += stone_total
            material_calculations.append({
                'item': 'Foundation Stones',
                'formula': f'{foundation_wall_area:.1f}m² × 45 stones/m² = {stones_needed} stones',
                'total': f"KES {stone_total:,.0f}"
            })

        # STEEL (all types except container and timber)
        steel_total = 0
        if construction_type not in ['container', 'timber']:
            # Ring beam steel - typically 4 bars (2 top, 2 bottom) with stirrups
            steel_bars = math.ceil((perimeter * 4) / 12) + math.ceil(perimeter * 2 / 12)  # Main bars + stirrups allowance
            steel_price = KenyanConstructionEstimator.STEEL_TYPES.get(f'{steel_type} ({steel_quality})', {}).get(
                'price_per_12m_bar', 1200)
            steel_total = steel_bars * steel_price
            materials.append({
                'name': f'Steel {steel_type} Ring Beam',
                'quantity': steel_bars,
                'unit': '12m bars',
                'unit_price': steel_price,
                'total': steel_total
            })
            material_cost += steel_total
            material_calculations.append({
                'item': 'Steel',
                'formula': f'{perimeter:.1f}m × 6 bars (main+stirrups) ÷ 12m = {steel_bars} bars',
                'total': f"KES {steel_total:,.0f}"
            })

        # CONCRETE MATERIALS
        cement_info = KenyanConstructionEstimator.CEMENT_TYPES.get(cement_type, {})
        sand_info = KenyanConstructionEstimator.SAND_TYPES.get(sand_type, {})
        ballast_info = KenyanConstructionEstimator.BALLAST_TYPES.get(ballast_type, {})

        # Cement - 6 bags per m³ concrete
        cement_needed = math.ceil(concrete_volume * 6)
        cement_price = cement_info.get('price_per_bag', 780)
        cement_total = cement_needed * cement_price
        materials.append({
            'name': f'{cement_type} Cement',
            'quantity': cement_needed,
            'unit': '50kg bags',
            'unit_price': cement_price,
            'total': cement_total
        })
        material_cost += cement_total
        material_calculations.append({
            'item': 'Cement',
            'formula': f'{concrete_volume:.2f}m³ × 6 bags/m³ = {cement_needed} bags',
            'total': f"KES {cement_total:,.0f}"
        })

        # Sand - 0.5m³ per m³ concrete (1:2:4 mix has 2 parts sand out of 7 total parts)
        sand_volume_needed = concrete_volume * 0.5
        sand_lorries = max(1, math.ceil(sand_volume_needed / 2.5))
        sand_price = sand_info.get('price_per_lorry', 9000)
        sand_total = sand_lorries * sand_price
        materials.append({
            'name': f'{sand_type} (8-ton lorry)',
            'quantity': sand_lorries,
            'unit': 'lorries',
            'unit_price': sand_price,
            'total': sand_total
        })
        material_cost += sand_total
        material_calculations.append({
            'item': 'Sand',
            'formula': f'{concrete_volume:.2f}m³ × 0.5m³ sand/m³ ÷ 2.5m³ per lorry = {sand_lorries} lorries',
            'total': f"KES {sand_total:,.0f}"
        })

        # Ballast - 1m³ per m³ concrete (1:2:4 mix has 4 parts ballast out of 7 total parts)
        ballast_volume_needed = concrete_volume
        ballast_lorries = max(1, math.ceil(ballast_volume_needed / 2.5))
        ballast_price = ballast_info.get('price_per_lorry', 10000)
        ballast_total = ballast_lorries * ballast_price
        materials.append({
            'name': f'{ballast_type} (8-ton lorry)',
            'quantity': ballast_lorries,
            'unit': 'lorries',
            'unit_price': ballast_price,
            'total': ballast_total
        })
        material_cost += ballast_total
        material_calculations.append({
            'item': 'Ballast',
            'formula': f'{concrete_volume:.2f}m³ ÷ 2.5m³ per lorry = {ballast_lorries} lorries',
            'total': f"KES {ballast_total:,.0f}"
        })

        # Hardcore
        hardcore_price = KenyanConstructionEstimator.HARDCORE_TYPES['Quarry dust (vumbi)']['price_per_lorry']
        hardcore_total = hardcore_lorries * hardcore_price
        materials.append({
            'name': 'Quarry dust/Vumbi (8-ton lorry)',
            'quantity': hardcore_lorries,
            'unit': 'lorries',
            'unit_price': hardcore_price,
            'total': hardcore_total
        })
        material_cost += hardcore_total
        material_calculations.append({
            'item': 'Hardcore',
            'formula': f'{hardcore_volume:.2f}m³ ÷ 2.5m³ per lorry = {hardcore_lorries} lorries',
            'total': f"KES {hardcore_total:,.0f}"
        })

        # LABOUR - REALISTIC TEAM based on volume of work
        # Foundation work rate: 1m³ of concrete requires approximately 2-3 labour days
        work_days = max(5, math.ceil(concrete_volume * 2))

        labour_team = {}

        # Always have supervisor
        labour_team['foreman'] = {
            'count': 1,
            'role': 'Site Foreman (Msimamizi)',
            'responsibility': 'Supervises all foundation work, sets levels, ensures quality',
            'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['site_foreman'],
            'days': work_days,
            'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['site_foreman'] * work_days
        }

        # Add masons for stone construction
        if construction_type == 'stone':
            labour_team['master_mason'] = {
                'count': 1,
                'role': 'Master Mason (Fundi Mkuu wa Jiwe)',
                'responsibility': 'Sets corners, guides stone laying, ensures wall alignment',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['master_mason'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['master_mason'] * work_days
            }
            labour_team['mason'] = {
                'count': 1,
                'role': 'Mason (Fundi wa Jiwe)',
                'responsibility': 'Lays foundation stones',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['mason'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['mason'] * work_days
            }

        # Add steel fixer if needed
        if construction_type not in ['container', 'timber'] and steel_total > 0:
            labour_team['steel_fixer'] = {
                'count': 1,
                'role': 'Steel Fixer (Fundi wa Chuma)',
                'responsibility': 'Cuts, bends and places reinforcement bars in ring beam',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['steel_fixer'],
                'days': max(2, work_days // 2),
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['steel_fixer'] * max(2, work_days // 2)
            }

        # General labourers - team size based on volume
        excavator_count = max(1, math.ceil(perimeter / 15))
        labour_team['excavators'] = {
            'count': excavator_count,
            'role': 'Excavators (Wachimbaji)',
            'responsibility': 'Dig trenches to required depth and width',
            'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['excavator'],
            'days': work_days,
            'total': excavator_count * KenyanConstructionEstimator.LABOUR_RATES['excavator'] * work_days
        }

        concrete_worker_count = max(1, math.ceil(concrete_volume / 2))
        labour_team['concrete_workers'] = {
            'count': concrete_worker_count,
            'role': 'Concrete Workers (Watengenezaji Zege)',
            'responsibility': 'Mix concrete, operate mixer, pour concrete',
            'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['concrete_worker'],
            'days': work_days,
            'total': concrete_worker_count * KenyanConstructionEstimator.LABOUR_RATES['concrete_worker'] * work_days
        }

        carrier_count = max(1, math.ceil(concrete_volume / 3))
        labour_team['carriers'] = {
            'count': carrier_count,
            'role': 'Material Carriers (Wachukuzi wa Vifaa)',
            'responsibility': 'Carry stones, water, sand to work area',
            'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['material_carrier'],
            'days': work_days,
            'total': carrier_count * KenyanConstructionEstimator.LABOUR_RATES['material_carrier'] * work_days
        }

        # Calculate totals
        total_workers = sum(worker['count'] for worker in labour_team.values())
        labour_total = sum(worker['total'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': material_calculations,
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_walls(project, construction_type='stone', stone_type=None,
                        cement_type='Bamburi', sand_type='River sand'):
        """Wall construction with REALISTIC material ratios"""
        building = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {})
        wall_height = building.get('wall_height', 2.7)

        perimeter = 2 * (project.length + project.width)
        gross_wall_area = perimeter * wall_height * project.floors
        openings_area = gross_wall_area * 0.15
        net_wall_area = gross_wall_area - openings_area

        # REQUIREMENTS
        requirements = {
            'stage': 'Wall Construction',
            'construction_type': KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['name'],
            'wall_height': f"{wall_height} meters",
            'wall_thickness': f"{KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['wall_thickness']}m",
            'gross_wall_area': f"{gross_wall_area:.1f} m²",
            'openings_deduction': f"15% ({openings_area:.1f} m²)",
            'net_wall_area': f"{net_wall_area:.1f} m²"
        }

        materials = []
        material_cost = 0
        material_calculations = []
        work_days = 0
        labour_team = {}

        # WALL CONSTRUCTION BASED ON TYPE
        if construction_type == 'stone':
            # STONE WALLS
            stones_per_m2 = 45
            stones_needed = math.ceil(net_wall_area * stones_per_m2)
            stone_price = KenyanConstructionEstimator.STONE_TYPES.get(stone_type or 'Machine cut 6x9', {}).get(
                'price_per_piece', 35)
            stone_total = stones_needed * stone_price

            # Cement for mortar - 1 bag per 15m² of wall (15mm thick mortar joints)
            cement_needed = math.ceil(net_wall_area / 15)
            cement_price = KenyanConstructionEstimator.CEMENT_TYPES.get(cement_type, {}).get('price_per_bag', 780)
            cement_total = cement_needed * cement_price

            # Sand - 0.1m³ per m² of wall for mortar
            sand_volume_needed = net_wall_area * 0.1
            sand_lorries = max(1, math.ceil(sand_volume_needed / 2.5))
            sand_price = KenyanConstructionEstimator.SAND_TYPES.get(sand_type, {}).get('price_per_lorry', 9000)
            sand_total = sand_lorries * sand_price

            materials = [
                {'name': f'{stone_type or "Machine cut"} Stones', 'quantity': stones_needed, 'unit': 'pieces',
                 'unit_price': stone_price, 'total': stone_total},
                {'name': f'{cement_type} Cement', 'quantity': cement_needed, 'unit': '50kg bags',
                 'unit_price': cement_price, 'total': cement_total},
                {'name': f'{sand_type} (8-ton lorry)', 'quantity': sand_lorries, 'unit': 'lorries',
                 'unit_price': sand_price, 'total': sand_total}
            ]
            material_cost = stone_total + cement_total + sand_total

            material_calculations = [
                {'item': 'Stones', 'formula': f'{net_wall_area:.1f}m² × 45 stones/m² = {stones_needed} stones',
                 'total': f"KES {stone_total:,.0f}"},
                {'item': 'Cement', 'formula': f'{net_wall_area:.1f}m² ÷ 15m² per bag = {cement_needed} bags',
                 'total': f"KES {cement_total:,.0f}"},
                {'item': 'Sand', 'formula': f'{net_wall_area:.1f}m² × 0.1m³/m² ÷ 2.5m³ per lorry = {sand_lorries} lorries',
                 'total': f"KES {sand_total:,.0f}"}
            ]

            # Labour for stone walls - mason can lay 10-15m² per day
            work_days = max(5, math.ceil(net_wall_area / 12))

            # Determine team size based on wall area
            mason_count = max(1, math.ceil(net_wall_area / 50))
            assistant_count = mason_count * 2
            labourer_count = mason_count

            labour_team = {
                'foreman': {
                    'count': 1,
                    'role': 'Site Foreman (Msimamizi)',
                    'responsibility': 'Supervises wall construction, checks plumb and level',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['site_foreman'],
                    'days': work_days,
                    'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['site_foreman'] * work_days
                },
                'master_mason': {
                    'count': 1,
                    'role': 'Master Mason (Fundi Mkuu)',
                    'responsibility': 'Sets corners, builds pillars, ensures alignment',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['master_mason'],
                    'days': work_days,
                    'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['master_mason'] * work_days
                },
                'mason': {
                    'count': mason_count,
                    'role': 'Mason (Fundi wa Jiwe)',
                    'responsibility': 'Builds wall face, installs door/window frames',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['mason'],
                    'days': work_days,
                    'total': mason_count * KenyanConstructionEstimator.LABOUR_RATES['mason'] * work_days
                },
                'mason_assistants': {
                    'count': assistant_count,
                    'role': 'Mason Assistants (Wasaidizi wa Fundi)',
                    'responsibility': 'Mix mortar, bring stones, keep masons supplied',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['mason_assistant'],
                    'days': work_days,
                    'total': assistant_count * KenyanConstructionEstimator.LABOUR_RATES['mason_assistant'] * work_days
                },
                'water_carriers': {
                    'count': 1,
                    'role': 'Water Carriers (Wachukuzi Maji)',
                    'responsibility': 'Fetch water for mixing, keep site watered',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['material_carrier'],
                    'days': work_days,
                    'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['material_carrier'] * work_days
                },
                'general_labourers': {
                    'count': labourer_count,
                    'role': 'General Labourers (Vibarua)',
                    'responsibility': 'Clean site, organize materials, assist where needed',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                    'days': work_days,
                    'total': labourer_count * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
                }
            }

        elif construction_type == 'timber':
            # TIMBER FRAME WALLS
            # Timber volume: studs at 600mm centres
            studs_needed = math.ceil(perimeter / 0.6) * math.ceil(wall_height / 2.4)  # 2.4m timber lengths
            timber_volume = studs_needed * 0.1 * 0.05 * 2.4  # 4x2 timber = 0.1×0.05m cross section
            timber_price = KenyanConstructionEstimator.TIMBER_TYPES['Softwood (Cypress/Pine)']['price_per_m3']
            timber_total = timber_volume * timber_price

            # Plywood sheathing
            plywood_area = net_wall_area * 2  # both sides
            plywood_sheets = math.ceil(plywood_area / 2.88)  # 8×4 sheet = 2.88m²
            plywood_price = 1200
            plywood_total = plywood_sheets * plywood_price

            # Insulation
            insulation_area = net_wall_area
            insulation_price = 900
            insulation_total = math.ceil(insulation_area) * insulation_price

            # Cladding
            cladding_area = net_wall_area
            cladding_price = 1600
            cladding_total = math.ceil(cladding_area) * cladding_price

            materials = [
                {'name': 'Structural Timber', 'quantity': round(timber_volume, 2), 'unit': 'm³',
                 'unit_price': timber_price, 'total': timber_total},
                {'name': 'Plywood Sheathing', 'quantity': plywood_sheets, 'unit': 'sheets',
                 'unit_price': plywood_price, 'total': plywood_total},
                {'name': 'Insulation', 'quantity': math.ceil(insulation_area), 'unit': 'm²',
                 'unit_price': insulation_price, 'total': insulation_total},
                {'name': 'External Cladding', 'quantity': math.ceil(cladding_area), 'unit': 'm²',
                 'unit_price': cladding_price, 'total': cladding_total}
            ]
            material_cost = timber_total + plywood_total + insulation_total + cladding_total

            material_calculations = [
                {'item': 'Timber', 'formula': f'{net_wall_area:.1f}m² timber frame = {timber_volume:.2f}m³', 'total': f"KES {timber_total:,.0f}"},
                {'item': 'Plywood', 'formula': f'{plywood_sheets} sheets both sides', 'total': f"KES {plywood_total:,.0f}"},
                {'item': 'Insulation', 'formula': f'{net_wall_area:.1f}m² insulation', 'total': f"KES {insulation_total:,.0f}"},
                {'item': 'Cladding', 'formula': f'{net_wall_area:.1f}m² cladding', 'total': f"KES {cladding_total:,.0f}"}
            ]

            # Labour for timber frame - carpenter can frame 20-25m² per day
            work_days = max(4, math.ceil(net_wall_area / 20))

            carpenter_count = max(1, math.ceil(net_wall_area / 80))

            labour_team = {
                'carpenter_lead': {
                    'count': 1,
                    'role': 'Lead Carpenter (Fundi Mkuu wa Mbao)',
                    'responsibility': 'Reads plans, cuts timber, assembles frames',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['carpenter'] + 200,
                    'days': work_days,
                    'total': 1 * (KenyanConstructionEstimator.LABOUR_RATES['carpenter'] + 200) * work_days
                },
                'carpenter': {
                    'count': carpenter_count,
                    'role': 'Carpenter (Fundi wa Mbao)',
                    'responsibility': 'Assists with frame assembly, fixes sheathing',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['carpenter'],
                    'days': work_days,
                    'total': carpenter_count * KenyanConstructionEstimator.LABOUR_RATES['carpenter'] * work_days
                },
                'carpenter_assistant': {
                    'count': carpenter_count,
                    'role': 'Carpenter Assistant (Msaidizi wa Fundi)',
                    'responsibility': 'Holds timbers, passes tools, prepares fixings',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['carpenter_assistant'],
                    'days': work_days,
                    'total': carpenter_count * KenyanConstructionEstimator.LABOUR_RATES['carpenter_assistant'] * work_days
                },
                'labourer': {
                    'count': 1,
                    'role': 'Labourer (Vibarua)',
                    'responsibility': 'Carries timber, cleans site, general support',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                    'days': work_days,
                    'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
                }
            }

        elif construction_type == 'steel':
            # STEEL FRAME WALLS
            steel_weight = net_wall_area * 12  # 12kg/m² typical for light gauge steel
            steel_price = KenyanConstructionEstimator.STEEL_FRAME_TYPES['Light Gauge Steel']['price_per_kg']
            steel_total = steel_weight * steel_price

            sheeting_area = net_wall_area
            sheeting_price = 1400
            sheeting_total = math.ceil(sheeting_area) * sheeting_price

            materials = [
                {'name': 'Light Gauge Steel Frame', 'quantity': round(steel_weight, 2), 'unit': 'kg',
                 'unit_price': steel_price, 'total': steel_total},
                {'name': 'Wall Sheeting/Cladding', 'quantity': math.ceil(sheeting_area), 'unit': 'm²',
                 'unit_price': sheeting_price, 'total': sheeting_total}
            ]
            material_cost = steel_total + sheeting_total

            material_calculations = [
                {'item': 'Steel Frame', 'formula': f'{net_wall_area:.1f}m² × 12kg/m² = {steel_weight:.0f}kg',
                 'total': f"KES {steel_total:,.0f}"},
                {'item': 'Cladding', 'formula': f'{net_wall_area:.1f}m² cladding', 'total': f"KES {sheeting_total:,.0f}"}
            ]

            work_days = max(3, math.ceil(net_wall_area / 30))
            erector_count = max(1, math.ceil(net_wall_area / 100))

            labour_team = {
                'steel_erector': {
                    'count': erector_count,
                    'role': 'Steel Erector (Fundi wa Steel)',
                    'responsibility': 'Frame assembly and erection',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['steel_erector'],
                    'days': work_days,
                    'total': erector_count * KenyanConstructionEstimator.LABOUR_RATES['steel_erector'] * work_days
                },
                'welder': {
                    'count': 1,
                    'role': 'Welder (Fundi wa Welding)',
                    'responsibility': 'Welding connections',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['welder'],
                    'days': work_days,
                    'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['welder'] * work_days
                }
            }

        elif construction_type == 'container':
            # CONTAINER WALLS
            container_count = max(1, math.ceil(project.floor_area() / 30))
            container_price = KenyanConstructionEstimator.CONTAINER_TYPES['20ft Standard']['price_per_unit']
            container_total = container_count * container_price

            # Insulation for container
            insulation_area = net_wall_area
            insulation_price = 900
            insulation_total = math.ceil(insulation_area) * insulation_price

            materials = [
                {'name': 'Shipping Container (20ft)', 'quantity': container_count, 'unit': 'units',
                 'unit_price': container_price, 'total': container_total},
                {'name': 'Insulation', 'quantity': math.ceil(insulation_area), 'unit': 'm²',
                 'unit_price': insulation_price, 'total': insulation_total}
            ]
            material_cost = container_total + insulation_total

            material_calculations = [
                {'item': 'Containers', 'formula': f'{project.floor_area():.1f}m² ÷ 30m² per container = {container_count} units', 'total': f"KES {container_total:,.0f}"},
                {'item': 'Insulation', 'formula': f'{net_wall_area:.1f}m² insulation', 'total': f"KES {insulation_total:,.0f}"}
            ]

            work_days = max(2, math.ceil(project.floors * 3))
            fabricator_count = max(1, math.ceil(container_count))

            labour_team = {
                'container_fabricator': {
                    'count': fabricator_count,
                    'role': 'Container Fabricator (Fundi wa Container)',
                    'responsibility': 'Cutting openings, modifications, insulation',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['container_fabricator'],
                    'days': work_days,
                    'total': fabricator_count * KenyanConstructionEstimator.LABOUR_RATES['container_fabricator'] * work_days
                }
            }

        elif construction_type == 'rammed_earth':
            # RAMMED EARTH WALLS
            wall_volume = net_wall_area * 0.3
            earth_price = KenyanConstructionEstimator.RAMMED_EARTH_TYPES['Stabilized Earth']['price_per_m3']
            earth_total = wall_volume * earth_price

            cement_needed = math.ceil(wall_volume * 0.05 * 6)  # 5% cement stabilization
            cement_price = KenyanConstructionEstimator.CEMENT_TYPES.get(cement_type, {}).get('price_per_bag', 780)
            cement_total = cement_needed * cement_price

            materials = [
                {'name': 'Stabilized Earth', 'quantity': math.ceil(wall_volume), 'unit': 'm³',
                 'unit_price': earth_price, 'total': earth_total},
                {'name': f'{cement_type} Cement (5% stabilization)', 'quantity': cement_needed, 'unit': 'bags',
                 'unit_price': cement_price, 'total': cement_total}
            ]
            material_cost = earth_total + cement_total

            material_calculations = [
                {'item': 'Earth', 'formula': f'{net_wall_area:.1f}m² × 0.3m thick = {wall_volume:.1f}m³', 'total': f"KES {earth_total:,.0f}"},
                {'item': 'Cement', 'formula': f'{wall_volume:.1f}m³ × 5% × 6 bags/m³ = {cement_needed} bags', 'total': f"KES {cement_total:,.0f}"}
            ]

            work_days = max(6, math.ceil(net_wall_area / 8))
            specialist_count = max(1, math.ceil(net_wall_area / 50))
            labourer_count = specialist_count * 2

            labour_team = {
                'rammed_earth_specialist': {
                    'count': specialist_count,
                    'role': 'Rammed Earth Specialist (Fundi wa Rammed Earth)',
                    'responsibility': 'Formwork and compaction',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['rammed_earth_specialist'],
                    'days': work_days,
                    'total': specialist_count * KenyanConstructionEstimator.LABOUR_RATES['rammed_earth_specialist'] * work_days
                },
                'labourer': {
                    'count': labourer_count,
                    'role': 'Labourer (Vibarua)',
                    'responsibility': 'Earth mixing, carrying',
                    'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                    'days': work_days,
                    'total': labourer_count * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
                }
            }

        else:
            return KenyanConstructionEstimator.calculate_walls(project, 'stone', stone_type, cement_type, sand_type)

        # Calculate totals
        total_workers = sum(worker['count'] for worker in labour_team.values())
        labour_total = sum(worker['total'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': material_calculations,
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_slab(project, construction_type='stone', cement_type='Bamburi',
                       sand_type='River sand', ballast_type='3/4" ballast', steel_quality='KS 95'):
        """Slab calculation with REALISTIC material ratios"""
        floor_area = project.floor_area()
        building = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {})
        steel_type = building.get('steel_type', 'D12')

        # Adjust slab thickness based on construction type
        if construction_type == 'container':
            thickness = 0.1
        elif construction_type == 'timber':
            thickness = 0.12
        elif construction_type == 'steel':
            thickness = 0.15
        elif construction_type == 'rammed_earth':
            thickness = 0.2
        else:  # stone
            thickness = building.get('slab_thickness', 0.15)

        concrete_volume = floor_area * thickness

        requirements = {
            'stage': 'Slab',
            'construction_type': KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['name'],
            'slab_thickness': f"{thickness * 1000:.0f}mm",
            'concrete_volume': f"{concrete_volume:.2f} m³",
            'concrete_mix': '1:2:4 (6 bags/m³)',
            'lorry_size': '8-ton lorries'
        }

        cement_info = KenyanConstructionEstimator.CEMENT_TYPES.get(cement_type, {})
        sand_info = KenyanConstructionEstimator.SAND_TYPES.get(sand_type, {})
        ballast_info = KenyanConstructionEstimator.BALLAST_TYPES.get(ballast_type, {})

        # Cement
        cement_needed = math.ceil(concrete_volume * 6)
        cement_price = cement_info.get('price_per_bag', 780)
        cement_total = cement_needed * cement_price

        # Sand - 0.5m³ per m³ concrete
        sand_volume_needed = concrete_volume * 0.5
        sand_lorries = max(1, math.ceil(sand_volume_needed / 2.5))
        sand_price = sand_info.get('price_per_lorry', 9000)
        sand_total = sand_lorries * sand_price

        # Ballast - 1m³ per m³ concrete
        ballast_lorries = max(1, math.ceil(concrete_volume / 2.5))
        ballast_price = ballast_info.get('price_per_lorry', 10000)
        ballast_total = ballast_lorries * ballast_price

        materials = [
            {'name': f'{cement_type} Cement', 'quantity': cement_needed, 'unit': '50kg bags',
             'unit_price': cement_price, 'total': cement_total},
            {'name': f'{sand_type} (8-ton lorry)', 'quantity': sand_lorries, 'unit': 'lorries',
             'unit_price': sand_price, 'total': sand_total},
            {'name': f'{ballast_type} (8-ton lorry)', 'quantity': ballast_lorries, 'unit': 'lorries',
             'unit_price': ballast_price, 'total': ballast_total}
        ]
        material_cost = cement_total + sand_total + ballast_total

        material_calculations = [
            {'item': 'Cement', 'formula': f'{concrete_volume:.2f}m³ × 6 bags/m³ = {cement_needed} bags', 'total': f"KES {cement_total:,.0f}"},
            {'item': 'Sand', 'formula': f'{concrete_volume:.2f}m³ × 0.5 ÷ 2.5m³ per lorry = {sand_lorries} lorries', 'total': f"KES {sand_total:,.0f}"},
            {'item': 'Ballast', 'formula': f'{concrete_volume:.2f}m³ ÷ 2.5m³ per lorry = {ballast_lorries} lorries', 'total': f"KES {ballast_total:,.0f}"}
        ]

        # Steel reinforcement (except container and timber)
        steel_total = 0
        if construction_type not in ['container', 'timber']:
            # Slab reinforcement: Y10@200mm centres both ways
            # Approximately 10kg/m²
            steel_weight = floor_area * 10
            # Convert to 12m bars (approx 10kg per bar)
            steel_bars = math.ceil(steel_weight / 10)
            steel_price = KenyanConstructionEstimator.STEEL_TYPES.get(f'{steel_type} ({steel_quality})', {}).get(
                'price_per_12m_bar', 1200)
            steel_total = steel_bars * steel_price
            materials.append({
                'name': f'Steel {steel_type} Reinforcement',
                'quantity': steel_bars, 'unit': '12m bars',
                'unit_price': steel_price, 'total': steel_total
            })
            material_cost += steel_total
            material_calculations.append({
                'item': 'Steel',
                'formula': f'{floor_area:.1f}m² × 10kg/m² ÷ 10kg/bar = {steel_bars} bars',
                'total': f"KES {steel_total:,.0f}"
            })

        # Labour
        work_days = max(2, math.ceil(concrete_volume / 5))

        labour_team = {
            'supervisor': {
                'count': 1,
                'role': 'Site Foreman (Msimamizi)',
                'responsibility': 'Supervises slab casting, ensures correct thickness and reinforcement',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['site_foreman'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['site_foreman'] * work_days
            }
        }

        # Steel fixer if needed
        if construction_type not in ['container', 'timber'] and steel_total > 0:
            labour_team['steel_fixer'] = {
                'count': 1,
                'role': 'Steel Fixer (Fundi wa Chuma)',
                'responsibility': 'Places and ties reinforcement bars, chairs and spacers',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['steel_fixer'],
                'days': max(1, work_days - 1),
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['steel_fixer'] * max(1, work_days - 1)
            }

        # Concrete team - based on volume
        concrete_worker_count = max(2, math.ceil(concrete_volume / 2))
        labour_team['concrete_workers'] = {
            'count': concrete_worker_count,
            'role': 'Concrete Workers (Wafanyakazi wa Zege)',
            'responsibility': 'Mix concrete, operate mixer, pour, vibrate and level slab',
            'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['concrete_worker'],
            'days': work_days,
            'total': concrete_worker_count * KenyanConstructionEstimator.LABOUR_RATES['concrete_worker'] * work_days
        }

        # Material carriers
        carrier_count = max(1, math.ceil(concrete_volume / 3))
        labour_team['carriers'] = {
            'count': carrier_count,
            'role': 'Material Carriers (Wachukuzi)',
            'responsibility': 'Bring materials to mixer, move concrete to slab area',
            'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['material_carrier'],
            'days': work_days,
            'total': carrier_count * KenyanConstructionEstimator.LABOUR_RATES['material_carrier'] * work_days
        }

        # Calculate totals
        total_workers = sum(worker['count'] for worker in labour_team.values())
        labour_total = sum(worker['total'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': material_calculations,
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days + 14  # Add curing time
        }

    @staticmethod
    def calculate_roofing(project, construction_type='stone', roofing_type=None):
        """Roofing calculation with realistic material requirements"""
        floor_area = project.floor_area()
        building = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {})

        if not roofing_type:
            roofing_type = building.get('roofing_type', 'Mabati 30 gauge')

        roofing_info = KenyanConstructionEstimator.ROOFING_TYPES.get(roofing_type, {})

        # Pitch factor: 1.2 for pitched roof, 1.0 for flat
        pitch_factor = 1.2 if project.building_type in ['Bungalow', 'Maisonette', 'Mansion'] else 1.0
        roof_area = floor_area * pitch_factor

        requirements = {
            'stage': 'Roofing',
            'roofing_material': roofing_type,
            'roof_area': f"{roof_area:.1f} m²",
            'roof_pitch': f"{pitch_factor} factor",
            'timber': 'Softwood framing'
        }

        materials = []
        material_calculations = []

        # Roofing sheets
        if 'mabati' in roofing_type.lower() or 'profile' in roofing_type.lower():
            coverage_per_sheet = 2.5
            sheets_needed = math.ceil(roof_area / coverage_per_sheet)
            sheet_price = roofing_info.get('price_per_sheet', 800)
            roofing_total = sheets_needed * sheet_price
            materials.append({
                'name': roofing_type,
                'quantity': sheets_needed,
                'unit': 'sheets',
                'unit_price': sheet_price,
                'total': roofing_total
            })
            material_calculations.append({
                'item': 'Roofing Sheets',
                'formula': f'{roof_area:.1f}m² ÷ 2.5m² per sheet = {sheets_needed} sheets',
                'total': f"KES {roofing_total:,.0f}"
            })
        else:
            roofing_total = roof_area * roofing_info.get('price_per_m2', 1700)
            materials.append({
                'name': roofing_type,
                'quantity': math.ceil(roof_area),
                'unit': 'm²',
                'unit_price': roofing_info.get('price_per_m2', 1700),
                'total': roofing_total
            })
            material_calculations.append({
                'item': 'Roofing',
                'formula': f'{roof_area:.1f}m² roofing',
                'total': f"KES {roofing_total:,.0f}"
            })

        # Timber structure - 0.03m³ per m² of roof area
        timber_volume = roof_area * 0.03
        timber_price = KenyanConstructionEstimator.TIMBER_TYPES['Softwood (Cypress/Pine)']['price_per_m3']
        timber_total = timber_volume * timber_price
        materials.append({
            'name': 'Roofing Timber',
            'quantity': round(timber_volume, 2),
            'unit': 'm³',
            'unit_price': timber_price,
            'total': timber_total
        })
        material_calculations.append({
            'item': 'Timber',
            'formula': f'{roof_area:.1f}m² × 0.03m³/m² = {timber_volume:.2f}m³',
            'total': f"KES {timber_total:,.0f}"
        })

        # Ridge cap, nails, etc.
        accessories_cost = math.ceil(roof_area * 100)  # KES 100/m² for accessories
        materials.append({
            'name': 'Roofing Accessories (nails, ridge cap, etc.)',
            'quantity': 1,
            'unit': 'lump sum',
            'unit_price': accessories_cost,
            'total': accessories_cost
        })
        material_calculations.append({
            'item': 'Accessories',
            'formula': f'{roof_area:.1f}m² × KES 100/m²',
            'total': f"KES {accessories_cost:,.0f}"
        })

        material_cost = roofing_total + timber_total + accessories_cost

        # Labour - carpenter can install 15-20m² of roofing per day
        work_days = max(3, math.ceil(roof_area / 15))
        carpenter_count = max(1, math.ceil(roof_area / 60))

        labour_team = {
            'roof_carpenter': {
                'count': carpenter_count,
                'role': 'Roof Carpenter (Fundi wa Paa)',
                'responsibility': 'Timber structure and roofing installation',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES.get('roof_carpenter', KenyanConstructionEstimator.LABOUR_RATES['carpenter']),
                'days': work_days,
                'total': carpenter_count * KenyanConstructionEstimator.LABOUR_RATES.get('roof_carpenter', KenyanConstructionEstimator.LABOUR_RATES['carpenter']) * work_days
            },
            'labourer': {
                'count': 1,
                'role': 'Labourer (Vibarua)',
                'responsibility': 'Carrying materials, support',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        # Add fabricator for steel frame
        if construction_type == 'steel':
            labour_team['steel_fabricator'] = {
                'count': 1,
                'role': 'Steel Fabricator (Fundi wa Chuma)',
                'responsibility': 'Steel roof truss fabrication',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['steel_fabricator'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['steel_fabricator'] * work_days
            }

        total_workers = sum(worker['count'] for worker in labour_team.values())
        labour_total = sum(worker['total'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': material_calculations,
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_site_preparation(project):
        """Site preparation with detailed labour breakdown"""
        floor_area = project.floor_area()
        site_area = floor_area * 1.5

        requirements = {
            'stage': 'Site Preparation',
            'site_area': f"{site_area:.1f} m²",
            'building_footprint': f"{floor_area:.1f} m²",
            'tasks': [
                'Bush clearing and vegetation removal',
                'Topsoil stripping (150mm deep)',
                'Site leveling and compaction',
                'Setting out building lines with profiles',
                'Marking foundation trenches'
            ]
        }

        # Labour - 1 worker can clear 30-40m² per day
        work_days = max(2, math.ceil(site_area / 30))
        worker_count = max(2, math.ceil(site_area / 50))

        labour_team = {
            'supervisor': {
                'count': 1,
                'role': 'Site Supervisor (Msimamizi wa Eneo)',
                'responsibility': 'Overall supervision, level checking, setting out',
                'daily_rate': 1200,
                'days': work_days,
                'total': 1 * 1200 * work_days
            },
            'clearing_workers': {
                'count': worker_count,
                'role': 'Clearing Workers (Wakataji Msitu)',
                'responsibility': 'Cutting bushes, removing vegetation, burning waste',
                'daily_rate': 600,
                'days': work_days,
                'total': worker_count * 600 * work_days
            },
            'excavators': {
                'count': worker_count,
                'role': 'Excavators (Wachimbaji)',
                'responsibility': 'Topsoil removal, leveling ground',
                'daily_rate': 700,
                'days': work_days,
                'total': worker_count * 700 * work_days
            },
            'general_labourers': {
                'count': worker_count,
                'role': 'General Labourers (Vibarua)',
                'responsibility': 'Carrying tools, assisting with measurements',
                'daily_rate': 500,
                'days': work_days,
                'total': worker_count * 500 * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': [],
            'material_calculations': [],
            'material_cost': 0,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_lintel(project, construction_type='stone'):
        """Lintel calculation with realistic material requirements"""
        perimeter = 2 * (project.length + project.width)
        lintel_length = perimeter * 0.8  # 80% of perimeter has lintels

        requirements = {
            'stage': 'Lintel',
            'lintel_length': f"{lintel_length:.1f} m",
            'construction_type': KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['name']
        }

        materials = []
        material_calculations = []
        material_cost = 0

        if construction_type == 'stone':
            # Concrete lintel - 150mm x 150mm
            lintel_volume = lintel_length * 0.15 * 0.15
            cement_needed = math.ceil(lintel_volume * 6)
            steel_bars = math.ceil((lintel_length * 4) / 12)  # 4 bars total
            sand_volume_needed = lintel_volume * 0.5
            sand_lorries = max(1, math.ceil(sand_volume_needed / 2.5))
            ballast_lorries = max(1, math.ceil(lintel_volume / 2.5))

            cement_total = cement_needed * 780
            steel_total = steel_bars * 1200
            sand_total = sand_lorries * 9000
            ballast_total = ballast_lorries * 10000
            material_cost = cement_total + steel_total + sand_total + ballast_total

            materials = [
                {'name': 'Cement', 'quantity': cement_needed, 'unit': 'bags', 'unit_price': 780, 'total': cement_total},
                {'name': 'Steel Bars', 'quantity': steel_bars, 'unit': '12m bars', 'unit_price': 1200, 'total': steel_total},
                {'name': 'Sand', 'quantity': sand_lorries, 'unit': 'lorries', 'unit_price': 9000, 'total': sand_total},
                {'name': 'Ballast', 'quantity': ballast_lorries, 'unit': 'lorries', 'unit_price': 10000, 'total': ballast_total}
            ]

            material_calculations = [
                {'item': 'Cement', 'formula': f'{lintel_volume:.2f}m³ × 6 bags/m³ = {cement_needed} bags', 'total': f"KES {cement_total:,.0f}"},
                {'item': 'Steel', 'formula': f'{lintel_length:.1f}m × 4 bars ÷ 12m = {steel_bars} bars', 'total': f"KES {steel_total:,.0f}"},
                {'item': 'Sand', 'formula': f'{lintel_volume:.2f}m³ × 0.5 ÷ 2.5m³ per lorry = {sand_lorries} lorries', 'total': f"KES {sand_total:,.0f}"},
                {'item': 'Ballast', 'formula': f'{lintel_volume:.2f}m³ ÷ 2.5m³ per lorry = {ballast_lorries} lorries', 'total': f"KES {ballast_total:,.0f}"}
            ]

        elif construction_type == 'timber':
            timber_volume = lintel_length * 0.15 * 0.05 * 2  # Double top plate
            timber_price = KenyanConstructionEstimator.TIMBER_TYPES['Treated Timber']['price_per_m3']
            timber_total = timber_volume * timber_price
            material_cost = timber_total
            materials = [
                {'name': 'Treated Timber Lintel', 'quantity': round(timber_volume, 2), 'unit': 'm³',
                 'unit_price': timber_price, 'total': timber_total}
            ]

        elif construction_type == 'steel':
            steel_weight = lintel_length * 8  # 8kg/m typical for steel lintel
            steel_price = KenyanConstructionEstimator.STEEL_FRAME_TYPES['Light Gauge Steel']['price_per_kg']
            steel_total = steel_weight * steel_price
            material_cost = steel_total
            materials = [
                {'name': 'Steel Lintel', 'quantity': round(steel_weight, 2), 'unit': 'kg',
                 'unit_price': steel_price, 'total': steel_total}
            ]

        else:
            material_cost = lintel_length * 800
            materials = [
                {'name': 'Lintel Materials', 'quantity': 1, 'unit': 'lump sum',
                 'unit_price': material_cost, 'total': material_cost}
            ]

        work_days = max(2, math.ceil(lintel_length / 15))

        labour_team = {
            'skilled_workers': {
                'count': 1,
                'role': 'Skilled Workers (Wafundi)',
                'responsibility': 'Lintel installation',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['skilled_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['skilled_labourer'] * work_days
            },
            'labourers': {
                'count': 1,
                'role': 'Labourers (Vibarua)',
                'responsibility': 'Mixing, carrying materials',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': material_calculations,
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_plumbing(project, construction_type='stone'):
        """Plumbing with detailed materials"""
        floor_area = project.floor_area() * project.floors
        # Typical: 1 water point per 10-15m²
        points = max(4, math.ceil(floor_area / 12))

        requirements = {
            'stage': 'Plumbing',
            'water_points': f"{points} points",
            'pipework': 'PVC Class 6 concealed',
            'fixtures': 'Basic sanitaryware'
        }

        # Detailed materials
        materials = [
            {'name': 'PVC Pipes 1/2" (water supply)', 'quantity': points * 2, 'unit': '6m lengths',
             'unit_price': 450, 'total': points * 2 * 450},
            {'name': 'PVC Pipes 2" (waste)', 'quantity': max(2, math.ceil(points / 3)), 'unit': '6m lengths',
             'unit_price': 800, 'total': max(2, math.ceil(points / 3)) * 800},
            {'name': 'Water Closet (WC)', 'quantity': max(1, math.ceil(project.floors)), 'unit': 'units',
             'unit_price': 4500, 'total': max(1, math.ceil(project.floors)) * 4500},
            {'name': 'Wash Basin', 'quantity': max(1, math.ceil(project.floors)), 'unit': 'units',
             'unit_price': 2800, 'total': max(1, math.ceil(project.floors)) * 2800},
            {'name': 'Kitchen Sink', 'quantity': 1, 'unit': 'unit',
             'unit_price': 3500, 'total': 3500},
            {'name': 'Shower Set', 'quantity': max(1, math.ceil(project.floors)), 'unit': 'sets',
             'unit_price': 3200, 'total': max(1, math.ceil(project.floors)) * 3200},
            {'name': 'Fittings & Accessories', 'quantity': points, 'unit': 'points',
             'unit_price': 1500, 'total': points * 1500},
        ]

        material_cost = sum(m['total'] for m in materials)

        work_days = max(3, math.ceil(points / 3))

        labour_team = {
            'plumber': {
                'count': 1,
                'role': 'Plumber (Fundi wa bomba)',
                'responsibility': 'Pipe installation, fixture fitting',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['plumber'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['plumber'] * work_days
            },
            'plumber_assistant': {
                'count': 1,
                'role': 'Plumber Assistant (Msaidizi wa Fundi)',
                'responsibility': 'Cutting pipes, carrying materials',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['plumber_assistant'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['plumber_assistant'] * work_days
            },
            'helper': {
                'count': 1,
                'role': 'Helper (Msaidizi)',
                'responsibility': 'Digging trenches, general support',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': [],
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_electrical(project, construction_type='stone'):
        """Electrical with detailed materials"""
        floor_area = project.floor_area() * project.floors
        # Typical: 1 point per 8-10m²
        points = max(6, math.ceil(floor_area / 8))

        requirements = {
            'stage': 'Electrical',
            'points': f"{points} points",
            'wiring': 'PVC conduit concealed',
            'board': 'Distribution board with breakers'
        }

        # Detailed materials
        materials = [
            {'name': 'PVC Conduit 20mm', 'quantity': points * 3, 'unit': '3m lengths',
             'unit_price': 180, 'total': points * 3 * 180},
            {'name': 'Copper Wire 1.5mm (lighting)', 'quantity': max(1, math.ceil(points / 6)), 'unit': 'rolls (90m)',
             'unit_price': 3200, 'total': max(1, math.ceil(points / 6)) * 3200},
            {'name': 'Copper Wire 2.5mm (sockets)', 'quantity': max(1, math.ceil(points / 4)), 'unit': 'rolls (90m)',
             'unit_price': 4500, 'total': max(1, math.ceil(points / 4)) * 4500},
            {'name': 'Light Switches', 'quantity': max(3, math.ceil(points / 3)), 'unit': 'units',
             'unit_price': 250, 'total': max(3, math.ceil(points / 3)) * 250},
            {'name': 'Socket Outlets', 'quantity': max(2, math.ceil(points / 4)), 'unit': 'units',
             'unit_price': 350, 'total': max(2, math.ceil(points / 4)) * 350},
            {'name': 'Ceiling Roses', 'quantity': max(2, math.ceil(points / 4)), 'unit': 'units',
             'unit_price': 180, 'total': max(2, math.ceil(points / 4)) * 180},
            {'name': 'LED Light Fittings', 'quantity': max(2, math.ceil(points / 4)), 'unit': 'units',
             'unit_price': 800, 'total': max(2, math.ceil(points / 4)) * 800},
            {'name': 'Distribution Board', 'quantity': 1, 'unit': 'unit',
             'unit_price': 3500, 'total': 3500},
        ]

        material_cost = sum(m['total'] for m in materials)

        work_days = max(3, math.ceil(points / 5))

        labour_team = {
            'electrician': {
                'count': 1,
                'role': 'Electrician (Fundi wa Umeme)',
                'responsibility': 'Wiring, installation, connections',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['electrician'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['electrician'] * work_days
            },
            'electrician_assistant': {
                'count': 1,
                'role': 'Electrician Assistant (Msaidizi wa Umeme)',
                'responsibility': 'Cutting conduit, pulling wires',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['electrician_assistant'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['electrician_assistant'] * work_days
            },
            'helper': {
                'count': 1,
                'role': 'Helper (Msaidizi)',
                'responsibility': 'Carrying materials, chiseling walls',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': [],
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_flooring(project, construction_type='stone'):
        """Flooring with detailed materials"""
        floor_area = project.floor_area() * project.floors

        requirements = {
            'stage': 'Flooring',
            'floor_area': f"{floor_area:.1f} m²",
            'tiles': '600x600mm ceramic',
            'screed': '50mm cement screed'
        }

        # Screed materials (50mm thick)
        screed_volume = floor_area * 0.05
        screed_cement = math.ceil(screed_volume * 6)  # 6 bags/m³
        screed_sand_volume = screed_volume * 0.5
        screed_sand = max(1, math.ceil(screed_sand_volume / 2.5))

        # Tile materials
        tile_area = floor_area * 1.05  # 5% wastage
        tile_cost = math.ceil(tile_area * 950)

        adhesive_bags = math.ceil(floor_area / 5)  # 1 bag per 5m²
        grout_bags = math.ceil(floor_area / 20)  # 1 bag per 20m²

        materials = [
            {'name': 'Cement for Screed', 'quantity': screed_cement, 'unit': 'bags',
             'unit_price': 780, 'total': screed_cement * 780},
            {'name': 'Sand for Screed', 'quantity': screed_sand, 'unit': 'lorries',
             'unit_price': 9000, 'total': screed_sand * 9000},
            {'name': 'Ceramic Tiles 600x600', 'quantity': math.ceil(tile_area), 'unit': 'm²',
             'unit_price': 950, 'total': math.ceil(tile_area) * 950},
            {'name': 'Tile Adhesive', 'quantity': adhesive_bags, 'unit': '25kg bags',
             'unit_price': 650, 'total': adhesive_bags * 650},
            {'name': 'Tile Grout', 'quantity': grout_bags, 'unit': '5kg bags',
             'unit_price': 450, 'total': grout_bags * 450},
        ]

        material_cost = sum(m['total'] for m in materials)

        # Labour - tiler can lay 10-15m² per day
        work_days = max(4, math.ceil(floor_area / 12))
        tiler_count = max(1, math.ceil(floor_area / 50))

        labour_team = {
            'tiler': {
                'count': tiler_count,
                'role': 'Tiler (Fundi wa Tiles)',
                'responsibility': 'Screeding, tile laying, cutting',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['tiler'],
                'days': work_days,
                'total': tiler_count * KenyanConstructionEstimator.LABOUR_RATES['tiler'] * work_days
            },
            'tiler_assistant': {
                'count': tiler_count,
                'role': 'Tiler Assistant (Msaidizi wa Tiles)',
                'responsibility': 'Mixing adhesive, carrying tiles',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['tiler_assistant'],
                'days': work_days,
                'total': tiler_count * KenyanConstructionEstimator.LABOUR_RATES['tiler_assistant'] * work_days
            },
            'labourer': {
                'count': 1,
                'role': 'Labourer (Vibarua)',
                'responsibility': 'Mixing screed, cleaning',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': [],
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_plastering(project, construction_type='stone'):
        """Plastering with realistic material ratios"""
        if construction_type != 'stone':
            return {
                'requirements': {'stage': 'Plastering', 'note': 'Not required for this construction type'},
                'materials': [],
                'material_cost': 0,
                'labour_cost': 0,
                'duration_days': 0
            }

        perimeter = 2 * (project.length + project.width)
        wall_height = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {}).get('wall_height', 2.7)

        internal_area = perimeter * wall_height * project.floors
        external_factor = 0.8 if project.building_type in ['Bungalow', 'Maisonette'] else 1.0
        external_area = perimeter * wall_height * external_factor
        total_plaster_area = internal_area + external_area

        requirements = {
            'stage': 'Plastering',
            'total_area': f"{total_plaster_area:.1f} m²",
            'mix': '1:4 cement:sand',
            'thickness': '15mm'
        }

        # Calculate materials for 15mm thick plaster
        plaster_volume = total_plaster_area * 0.015
        cement_needed = math.ceil(plaster_volume * 6 * 0.2)  # 20% of volume is cement in 1:4 mix
        sand_volume_needed = plaster_volume * 0.8  # 80% of volume is sand
        sand_lorries = max(1, math.ceil(sand_volume_needed / 2.5))

        cement_price = 780
        sand_price = 9000

        cement_total = cement_needed * cement_price
        sand_total = sand_lorries * sand_price
        material_cost = cement_total + sand_total

        materials = [
            {
                'name': 'Cement for Plaster',
                'quantity': cement_needed,
                'unit': '50kg bags',
                'unit_price': cement_price,
                'total': cement_total
            },
            {
                'name': 'Plaster Sand',
                'quantity': sand_lorries,
                'unit': '8-ton lorries',
                'unit_price': sand_price,
                'total': sand_total
            }
        ]

        material_calculations = [
            {
                'item': 'Cement',
                'formula': f"{total_plaster_area:.1f}m² × 0.015m thick × 20% × 6 bags/m³ = {cement_needed} bags",
                'total': f"KES {cement_total:,.0f}"
            },
            {
                'item': 'Sand',
                'formula': f"{total_plaster_area:.1f}m² × 0.015m × 80% ÷ 2.5m³ per lorry = {sand_lorries} lorries",
                'total': f"KES {sand_total:,.0f}"
            }
        ]

        # Labour - plasterer can do 15-20m² per day
        work_days = max(5, math.ceil(total_plaster_area / 15))
        plasterer_count = max(1, math.ceil(total_plaster_area / 60))

        labour_team = {
            'plasterer_lead': {
                'count': 1,
                'role': 'Lead Plasterer (Fundi Mkuu wa Chapi)',
                'responsibility': 'Sets levels, does corners and reveals',
                'daily_rate': 1500,
                'days': work_days,
                'total': 1 * 1500 * work_days
            },
            'plasterer': {
                'count': plasterer_count,
                'role': 'Plasterer (Fundi wa Chapi)',
                'responsibility': 'Applies plaster to walls',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['plasterer'],
                'days': work_days,
                'total': plasterer_count * KenyanConstructionEstimator.LABOUR_RATES['plasterer'] * work_days
            },
            'plasterer_assistant': {
                'count': plasterer_count,
                'role': 'Plasterer Assistant (Msaidizi wa Chapi)',
                'responsibility': 'Mixing, carrying plaster',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['plasterer_assistant'],
                'days': work_days,
                'total': plasterer_count * KenyanConstructionEstimator.LABOUR_RATES['plasterer_assistant'] * work_days
            },
            'labourer': {
                'count': 1,
                'role': 'Labourer (Vibarua)',
                'responsibility': 'Bringing materials, water',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': material_calculations,
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_painting(project, construction_type='stone', paint_type=None):
        """Painting with detailed materials"""
        perimeter = 2 * (project.length + project.width)
        wall_height = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {}).get('wall_height', 2.7)

        wall_area = perimeter * wall_height * project.floors * 0.85
        ceiling_area = project.length * project.width * project.floors
        total_area = wall_area + ceiling_area

        if not paint_type:
            paint_type = 'Premium Acrylic Emulsion'

        paint_info = KenyanConstructionEstimator.PAINT_TYPES.get(paint_type, KenyanConstructionEstimator.PAINT_TYPES['Premium Acrylic Emulsion'])

        requirements = {
            'stage': 'Painting',
            'total_area': f"{total_area:.1f} m²",
            'paint_type': paint_type,
            'coats': '2 coats + primer'
        }

        # Paint calculation
        coverage_per_tin = paint_info['coverage_per_tin_m2']
        paint_tins = math.ceil(total_area / coverage_per_tin * 2)  # 2 coats
        primer_tins = math.ceil(total_area / 40)  # Primer covers more

        paint_total = paint_tins * paint_info['price_per_5l_tin']
        primer_total = primer_tins * KenyanConstructionEstimator.PAINT_TYPES['Primer']['price_per_5l_tin']

        # Other materials
        masking_tape = math.ceil(perimeter * 0.5)
        sandpaper = math.ceil(total_area / 50)
        brushes_rollers = 1

        materials = [
            {'name': f'{paint_type} Paint', 'quantity': paint_tins, 'unit': '5L tins',
             'unit_price': paint_info['price_per_5l_tin'], 'total': paint_total},
            {'name': 'Primer', 'quantity': primer_tins, 'unit': '5L tins',
             'unit_price': KenyanConstructionEstimator.PAINT_TYPES['Primer']['price_per_5l_tin'], 'total': primer_total},
            {'name': 'Masking Tape', 'quantity': masking_tape, 'unit': 'rolls',
             'unit_price': 150, 'total': masking_tape * 150},
            {'name': 'Sandpaper', 'quantity': sandpaper, 'unit': 'sheets',
             'unit_price': 50, 'total': sandpaper * 50},
            {'name': 'Brushes & Rollers', 'quantity': 1, 'unit': 'set',
             'unit_price': 1200, 'total': 1200},
        ]

        material_cost = sum(m['total'] for m in materials)

        # Labour - painter can do 20-25m² per day
        work_days = max(4, math.ceil(total_area / 20))
        painter_count = max(1, math.ceil(total_area / 80))

        labour_team = {
            'painter': {
                'count': painter_count,
                'role': 'Painter (Fundi wa Rangi)',
                'responsibility': 'Painting walls and ceilings',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['painter'],
                'days': work_days,
                'total': painter_count * KenyanConstructionEstimator.LABOUR_RATES['painter'] * work_days
            },
            'painter_assistant': {
                'count': painter_count,
                'role': 'Painter Assistant (Msaidizi wa Rangi)',
                'responsibility': 'Preparation, masking, cleaning',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['painter_assistant'],
                'days': work_days,
                'total': painter_count * KenyanConstructionEstimator.LABOUR_RATES['painter_assistant'] * work_days
            },
            'labourer': {
                'count': 1,
                'role': 'Labourer (Vibarua)',
                'responsibility': 'Moving furniture, cleaning',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': [],
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_finishes(project, construction_type='stone'):
        """Finishes - doors, windows, ironmongery"""
        floor_area = project.floor_area() * project.floors

        # Typical: 1 door per 15-20m², 1 window per 10-15m²
        doors = max(3, math.ceil(floor_area / 15))
        windows = max(4, math.ceil(floor_area / 12))
        window_area = windows * 1.5  # Average window size 1.5m²

        requirements = {
            'stage': 'Finishes',
            'doors': f"{doors} hardwood doors",
            'windows': f"{windows} aluminium windows",
            'window_area': f"{window_area:.1f} m²",
            'ironmongery': 'Locks, handles, hinges'
        }

        materials = [
            {'name': 'Hardwood Panel Doors', 'quantity': doors, 'unit': 'units',
             'unit_price': 7500, 'total': doors * 7500},
            {'name': 'Aluminium Sliding Windows', 'quantity': window_area, 'unit': 'm²',
             'unit_price': 6000, 'total': window_area * 6000},
            {'name': 'Door Lock Sets', 'quantity': doors, 'unit': 'sets',
             'unit_price': 1200, 'total': doors * 1200},
            {'name': 'Door Handles', 'quantity': doors, 'unit': 'pairs',
             'unit_price': 600, 'total': doors * 600},
            {'name': 'Hinges', 'quantity': doors * 3, 'unit': 'pairs',
             'unit_price': 300, 'total': doors * 3 * 300},
            {'name': 'Window Stays & Fasteners', 'quantity': windows, 'unit': 'sets',
             'unit_price': 400, 'total': windows * 400},
        ]

        material_cost = sum(m['total'] for m in materials)

        work_days = max(3, math.ceil((doors + windows) / 3))

        labour_team = {
            'finish_carpenter': {
                'count': 1,
                'role': 'Finish Carpenter (Fundi wa Kumalizia)',
                'responsibility': 'Door hanging, ironmongery installation',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['finish_carpenter'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['finish_carpenter'] * work_days
            },
            'window_fitter': {
                'count': 1,
                'role': 'Window Fitter (Fundi wa Windows)',
                'responsibility': 'Window installation',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['carpenter'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['carpenter'] * work_days
            },
            'helper': {
                'count': 1,
                'role': 'Helper (Msaidizi)',
                'responsibility': 'Carrying doors/windows, holding',
                'daily_rate': KenyanConstructionEstimator.LABOUR_RATES['general_labourer'],
                'days': work_days,
                'total': 1 * KenyanConstructionEstimator.LABOUR_RATES['general_labourer'] * work_days
            }
        }

        labour_total = sum(worker['total'] for worker in labour_team.values())
        total_workers = sum(worker['count'] for worker in labour_team.values())

        labour_calculations = [
            {
                'employee': f"{worker['count']}× {worker['role']}",
                'responsibility': worker['responsibility'],
                'count': worker['count'],
                'daily_rate_per_person': worker['daily_rate'],
                'days': worker['days'],
                'total': worker['total'],
                'breakdown': f"{worker['count']} persons × KES {worker['daily_rate']:,.0f} × {worker['days']} days = KES {worker['total']:,.0f}"
            }
            for worker in labour_team.values()
        ]

        labour_calculations.append({
            'employee': 'TOTAL LABOUR TEAM',
            'count': total_workers,
            'total': labour_total,
            'breakdown': f'Total {total_workers} workers over {work_days} days'
        })

        return {
            'requirements': requirements,
            'materials': materials,
            'material_calculations': [],
            'material_cost': material_cost,
            'labour': labour_team,
            'labour_calculations': labour_calculations,
            'labour_cost': labour_total,
            'total_workers': total_workers,
            'work_days': work_days,
            'duration_days': work_days
        }

    @staticmethod
    def calculate_project_timeline(project, construction_type='stone'):
        """Calculate project timeline"""
        base_duration = sum(KenyanConstructionEstimator.STAGE_DURATIONS.values())
        building_info = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {})
        duration_factor = building_info.get('duration_factor', 1.0)

        speed_factor = KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['speed_factor']
        total_days = math.ceil(base_duration * duration_factor * speed_factor)

        schedule = []
        current_date = datetime.now()

        for stage_name, stage_days in KenyanConstructionEstimator.STAGE_DURATIONS.items():
            adjusted_days = math.ceil(stage_days * duration_factor * speed_factor)

            start_date = current_date
            end_date = current_date + timedelta(days=adjusted_days)

            schedule.append({
                'stage_name': stage_name,
                'duration_days': adjusted_days,
                'planned_start': start_date.strftime('%d/%m/%Y'),
                'planned_end': end_date.strftime('%d/%m/%Y')
            })

            current_date = end_date

        return schedule

    @staticmethod
    def validate_construction_type(project, construction_type):
        """Check if construction type is allowed"""
        building_info = KenyanConstructionEstimator.BUILDING_TYPES.get(project.building_type, {})
        allowed = building_info.get('allowed_constructions', ['stone'])

        if construction_type in allowed:
            return True, None
        else:
            return False, f"{construction_type} construction is not recommended for {project.building_type}. Allowed types: {', '.join(allowed)}"

    @staticmethod
    def calculate_project_summary(project, construction_type='stone', selected_stages=None):
        """Calculate complete project estimate"""
        valid, message = KenyanConstructionEstimator.validate_construction_type(project, construction_type)
        if not valid:
            return {'error': True, 'message': message}

        all_stages = {
            'Site Preparation': KenyanConstructionEstimator.calculate_site_preparation(project),
            'Foundation': KenyanConstructionEstimator.calculate_foundation(project, construction_type),
            'Slab': KenyanConstructionEstimator.calculate_slab(project, construction_type),
            'Wall Construction': KenyanConstructionEstimator.calculate_walls(project, construction_type),
            'Lintel': KenyanConstructionEstimator.calculate_lintel(project, construction_type),
            'Roofing': KenyanConstructionEstimator.calculate_roofing(project, construction_type),
            'Plumbing': KenyanConstructionEstimator.calculate_plumbing(project, construction_type),
            'Electrical': KenyanConstructionEstimator.calculate_electrical(project, construction_type),
            'Plastering': KenyanConstructionEstimator.calculate_plastering(project, construction_type),
            'Flooring': KenyanConstructionEstimator.calculate_flooring(project, construction_type),
            'Painting': KenyanConstructionEstimator.calculate_painting(project, construction_type),
            'Finishes': KenyanConstructionEstimator.calculate_finishes(project, construction_type)
        }

        if selected_stages:
            stages = [all_stages[stage] for stage in selected_stages if stage in all_stages]
        else:
            stages = list(all_stages.values())

        total_materials = sum(s.get('material_cost', 0) for s in stages)
        total_labour = sum(s.get('labour_cost', 0) for s in stages)
        total_subtotal = total_materials + total_labour
        total_contingency = round(total_subtotal * 0.1)
        total_cost = total_subtotal + total_contingency

        timeline = KenyanConstructionEstimator.calculate_project_timeline(project, construction_type)
        start_date = datetime.now()
        end_date = start_date + timedelta(days=sum(s.get('duration_days', 0) for s in stages))

        return {
            'construction_type': construction_type,
            'construction_name': KenyanConstructionEstimator.CONSTRUCTION_TYPES[construction_type]['name'],
            'stages': stages,
            'total_materials': total_materials,
            'total_labour': total_labour,
            'total_subtotal': total_subtotal,
            'total_contingency': total_contingency,
            'total_cost': total_cost,
            'start_date': start_date.strftime('%d/%m/%Y'),
            'end_date': end_date.strftime('%d/%m/%Y'),
            'duration_days': sum(s.get('duration_days', 0) for s in stages),
            'duration_months': round(sum(s.get('duration_days', 0) for s in stages) / 30, 1),
            'timeline': timeline
        }