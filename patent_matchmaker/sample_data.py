"""Built-in curated university patents, research outputs, and industry R&D needs."""

from __future__ import annotations

from .models import IndustryNeed, ResearchAsset

SAMPLE_ASSETS: list[ResearchAsset] = [
    ResearchAsset(
        id="ITB-PAT-2026-001",
        title="Organic-Acid Hydrometallurgical Recovery of Lithium and Cobalt from Spent EV Batteries",
        asset_type="patent",
        university="Institut Teknologi Bandung (ITB)",
        lab_or_faculty="FTMD — Metallurgy & Battery Recycling Lab",
        inventors=["Dr. R. Pratama", "Prof. S. Wijaya"],
        trl=6,
        sectors=["EV & Energy Storage", "Mining & Metallurgy"],
        keywords=["li-ion", "battery", "recycling", "hydrometallurgy", "cobalt", "nickel", "lithium", "cathode"],
        abstract=(
            "A closed-loop organic acid leaching and selective precipitation process that recovers "
            "97.4% lithium and 98.1% cobalt/nickel from spent NMC and LFP lithium-ion battery black mass "
            "at moderate temperatures without toxic mineral acid emissions."
        ),
        claims_or_findings=[
            "Uses biodegradable citric-malic acid mixture achieving >97% cathode metal extraction in 90 minutes at 65C.",
            "Eliminates SOx/NOx off-gas scrubbing required by conventional sulfuric acid smelters.",
            "Bench-scale pilot (50 kg/batch) validated battery-grade Li2CO3 purity >99.5%.",
        ],
        patent_number="IDP000091421",
        year=2026,
        licensing_status="available",
    ),
    ResearchAsset(
        id="ITB-PAT-2026-002",
        title="Chitosan-Graphene Oxide Ultrafiltration Membrane for Textile Dye & Heavy Metal Wastewater",
        asset_type="patent",
        university="Institut Teknologi Bandung (ITB)",
        lab_or_faculty="FTI — Chemical Engineering Membrane Group",
        inventors=["Dr. A. Nugroho", "D. Lestari, M.T."],
        trl=7,
        sectors=["Water & Environment", "Textile & Apparel"],
        keywords=["wastewater", "membrane", "filtration", "textile", "dye", "chitosan", "graphene", "heavy metal"],
        abstract=(
            "Bio-composite hollow-fiber ultrafiltration membrane functionalized with graphene oxide "
            "nanosheets for continuous removal of reactive textile dyes and hexavalent chromium "
            "from industrial effluent with anti-fouling surface properties."
        ),
        claims_or_findings=[
            "Rejects 99.2% of reactive azo dyes and 96.5% of Cr(VI) ions at 2.5 bar operating pressure.",
            "Bio-derived chitosan matrix reduces membrane replacement cost by 35% vs synthetic PVDF.",
            "Field-tested for 1,200 hours on Bandung textile cluster wastewater with <8% flux decline.",
        ],
        patent_number="IDP000092108",
        year=2026,
        licensing_status="co_development",
    ),
    ResearchAsset(
        id="ITB-RES-2026-003",
        title="Edge-AI Triaxial Vibration Sensor for Predictive Maintenance of Rotating Factory Machinery",
        asset_type="prototype",
        university="Institut Teknologi Bandung (ITB)",
        lab_or_faculty="STEI — Industrial IoT & Embedded AI Lab",
        inventors=["Prof. H. Santoso", "R. Kurniawan, M.Sc."],
        trl=7,
        sectors=["Smart Manufacturing", "Mining & Metallurgy"],
        keywords=["predictive maintenance", "edge ai", "vibration", "iot", "sensor", "bearing", "anomaly detection"],
        abstract=(
            "Low-power MEMS triaxial accelerometer node running quantized 1D-CNN anomaly detection "
            "directly on-device to forecast bearing wear and shaft misalignment in pumps, crushers, "
            "and CNC spindles up to 14 days before unplanned downtime."
        ),
        claims_or_findings=[
            "On-chip TinyML inference (<12 mW active draw) cuts wireless bandwidth usage by 94%.",
            "Achieved 95.8% F1-score predicting bearing spalling across 40 industrial motors.",
            "IP67 ruggedized enclosure supports Modbus/OPC-UA integration into existing SCADA systems.",
        ],
        patent_number="P00202601844",
        year=2026,
        licensing_status="available",
    ),
    ResearchAsset(
        id="UI-PAT-2026-004",
        title="Enzymatic Esterification of Crude Palm Oil into High-Flashpoint Biodegradable Industrial Lubricant",
        asset_type="patent",
        university="Universitas Indonesia (UI)",
        lab_or_faculty="Faculty of Engineering — Oleochemical Process Lab",
        inventors=["Prof. M. Siregar", "Dr. F. Putri"],
        trl=5,
        sectors=["Petrochemical & Bio-based Materials", "Energy"],
        keywords=["palm oil", "biolubricant", "oleochemical", "enzyme", "catalyst", "biodegradable", "synthetic ester"],
        abstract=(
            "Immobilized lipase biocatalytic process converting palm fatty acid distillate (PFAD) "
            "into trimethylolpropane ester base oil with superior thermal oxidation stability and "
            ">90% 28-day biodegradability for hydraulic and transformer fluids."
        ),
        claims_or_findings=[
            "Operates at mild 55C temperature with reusable immobilized enzyme over 25 reaction cycles.",
            "Flashpoint exceeds 285C with viscosity index 178, matching ISO VG 46 hydraulic specs.",
        ],
        patent_number="IDP000089773",
        year=2025,
        licensing_status="available",
    ),
    ResearchAsset(
        id="UGM-RES-2026-005",
        title="Low-Carbon Geopolymer Concrete Binder Using Coal Fly Ash and Nickel Slag Aggregate",
        asset_type="research",
        university="Universitas Gadjah Mada (UGM)",
        lab_or_faculty="Faculty of Engineering — Sustainable Construction Lab",
        inventors=["Dr. B. Hartono", "I. Kusuma, M.Eng."],
        trl=6,
        sectors=["Construction & Cement", "Mining & Metallurgy"],
        keywords=["geopolymer", "concrete", "cement", "fly ash", "nickel slag", "low-carbon", "decarbonization"],
        abstract=(
            "Clinker-free alkali-activated geopolymer binder utilizing power-plant fly ash and "
            "ferronickel smelter slag to produce structural precast concrete with 72% lower "
            "embodied CO2 emissions compared to Ordinary Portland Cement (OPC)."
        ),
        claims_or_findings=[
            "28-day compressive strength reaches 52 MPa under ambient curing conditions.",
            "Demonstrates 3x higher sulfate and chloride resistance for coastal port infrastructure.",
        ],
        patent_number="",
        year=2026,
        licensing_status="co_development",
    ),
    ResearchAsset(
        id="ITS-PAT-2026-006",
        title="Photobioreactor Raceway with Spirulina Microalgae for Flue-Gas CO2 Bio-Capture and Biomass Valorization",
        asset_type="patent",
        university="Institut Teknologi Sepuluh Nopember (ITS)",
        lab_or_faculty="Marine & Bioenergy Systems Center",
        inventors=["Dr. T. Widodo", "N. Rahmawati, M.T."],
        trl=5,
        sectors=["Carbon Capture & Clean Energy", "Food & Biotech"],
        keywords=["co2", "carbon capture", "microalgae", "bioreactor", "flue gas", "decarbonization", "biomass"],
        abstract=(
            "Modular vertical-column airlift photobioreactor engineered for direct flue-gas sparging "
            "from industrial boilers, achieving 1.9 kg CO2 fixation per kg dry microalgae biomass "
            "while co-producing protein-rich aquaculture feed."
        ),
        claims_or_findings=[
            "Custom micro-bubble diffuser increases CO2 mass transfer efficiency by 42%.",
            "Tolerates up to 12% CO2 and 80 ppm NOx in simulated cement-kiln exhaust.",
        ],
        patent_number="IDP000090512",
        year=2026,
        licensing_status="available",
    ),
    ResearchAsset(
        id="IPB-PAT-2026-007",
        title="Cassava-Starch & Seaweed Nanocellulose Active Packaging Film with Antimicrobial Essential Oil",
        asset_type="patent",
        university="IPB University",
        lab_or_faculty="Department of Agroindustrial Technology",
        inventors=["Prof. E. Suryani", "Dr. K. Hidayat"],
        trl=6,
        sectors=["Food & Packaging", "Petrochemical & Bio-based Materials"],
        keywords=["bioplastic", "biopolymer", "packaging", "biodegradable", "cassava", "nanocellulose", "food safety"],
        abstract=(
            "Home-compostable thermoplastic bioplastic film reinforced with bacterial/seaweed "
            "nanocellulose and encapsulated lemongrass oil, extending chilled meat and fresh "
            "produce shelf life by 45% while decomposing within 45 days in soil."
        ),
        claims_or_findings=[
            "Tensile strength of 38 MPa and water-vapor barrier improved 2.4x over native starch films.",
            "Compatible with existing blown-film extrusion lines at 135-150C.",
        ],
        patent_number="IDP000093004",
        year=2026,
        licensing_status="available",
    ),
    ResearchAsset(
        id="ITB-RES-2026-008",
        title="Multispectral Drone Vision & Deep Learning Pipeline for Oil Palm Stress and Ganoderma Early Detection",
        asset_type="research",
        university="Institut Teknologi Bandung (ITB)",
        lab_or_faculty="SITH & Remote Sensing Agritech Consortium",
        inventors=["Dr. L. Hakim", "P. Aditya, M.Si."],
        trl=6,
        sectors=["Agriculture & Plantation", "Smart Manufacturing"],
        keywords=["agriculture", "drone", "multispectral", "computer vision", "deep learning", "palm oil", "crop"],
        abstract=(
            "Automated UAV multispectral imagery processing pipeline combining NDVI/NDRE spectral "
            "indices with Vision Transformer segmentation to detect basal stem rot (Ganoderma) and "
            "nitrogen deficiency across large plantations 6 months before visual symptoms."
        ),
        claims_or_findings=[
            "Maps 500 hectares/hour with 91.4% classification accuracy validated against lab PCR assays.",
            "Generates variable-rate prescription maps compatible with precision spraying drones.",
        ],
        patent_number="",
        year=2026,
        licensing_status="open_research",
    ),
]

SAMPLE_NEEDS: list[IndustryNeed] = [
    IndustryNeed(
        id="IND-NEED-01",
        company="PT Nusantara Battery Metals",
        sector="EV & Energy Storage",
        problem_statement=(
            "We need a low-emission hydrometallurgical process to recycle spent lithium-ion EV "
            "batteries and recover high-purity lithium, nickel, and cobalt from black mass."
        ),
        target_trl=6,
        required_keywords=["battery", "recycling", "lithium", "cobalt", "hydrometallurgy"],
        timeline_months=12,
    ),
    IndustryNeed(
        id="IND-NEED-02",
        company="PT Tekstil Hijau Citarum",
        sector="Textile & Apparel",
        problem_statement=(
            "Seeking an anti-fouling membrane filtration technology to treat textile dyeing "
            "wastewater and remove heavy metals so treated water can be reused in production."
        ),
        target_trl=7,
        required_keywords=["wastewater", "membrane", "textile", "dye"],
        timeline_months=9,
    ),
    IndustryNeed(
        id="IND-NEED-03",
        company="PT Semen Rendah Karbon Indonesia",
        sector="Construction & Cement",
        problem_statement=(
            "Looking for clinker-free low-carbon cement or geopolymer concrete formulations using "
            "fly ash and smelter slag, plus kiln CO2 capture options."
        ),
        target_trl=5,
        required_keywords=["geopolymer", "fly ash", "low-carbon", "co2"],
        timeline_months=18,
    ),
]
