"""Everything the site says, separated from how it is drawn.

One file to edit when a product changes, a price list arrives or a new
service is added. Nobody needs to touch a template to change a sentence,
which was the whole complaint about the old site needing a developer.
"""

SITE = {
    "name": "Neatcom",
    "legal": "Neatcom Communications Ltd",
    "origin": "https://neatcom.co.uk",
    "tel_display": "024 7672 6618",
    "tel_link": "+442476726618",
    "whatsapp": "447974599717",
    "email": "info@neatcom.co.uk",
    "logo": "https://www.neatcom.co.uk/wp-content/uploads/2024/05/"
            "logo_80a7841119aa47abe7f20ea25b1555eb_1x-1.png",
    # Where the site is served from. Empty for a real domain at the root;
    # "/neatcom-market" when GitHub Pages serves it out of a project repo,
    # because every internal link and asset path has to carry the prefix.
    "base": "/neatcom-market",
    # A preview copy must not compete with the client's live site in search,
    # so a staged build is marked noindex and points its canonical at itself.
    # Set False only when this becomes the real site on the real domain.
    "staging": True,
    "preview_origin": "https://varaprasad1016.github.io",
    # Where a submitted enquiry is POSTed as JSON. Blank until the CRM or
    # form service is chosen; the form says so plainly rather than
    # pretending to have sent something.
    "lead_endpoint": "",
}

MEDIA = "https://www.neatcom.co.uk/wp-content/uploads/"

# What the business leads with now. DVS, FORS and TPMS are still sold and
# still earn search traffic, but they are no longer the pitch: they sit
# behind /compliance/ rather than at the front of the navigation.
NAV = [
    ("/ai-cameras/", "AI cameras"),
    ("/driver-monitoring/", "Driver monitoring"),
    ("/adas/", "ADAS"),
    ("/dash-cams/", "Dash cams"),
    ("/tachograph/", "Tachograph"),
    ("/fleet-tracking/", "Tracking"),
    ("/products/", "Products"),
    ("/compliance/", "Compliance"),
    ("/contact/", "Contact"),
]

# What an AI camera actually flags, in the cab and on the upload. The whole
# commercial argument rests on this list being specific. "AI powered" means
# nothing to a transport manager; "phone to the ear, driver warned before
# the office sees it" means something.
DMS_EVENTS = [
    ("Phone use", "Hand to ear or a handset in view while the vehicle is moving."),
    ("Distraction", "Eyes off the road ahead for longer than a set interval."),
    ("Fatigue", "Eye closure, blink rate and head nod, caught before the driver notices it."),
    ("Smoking", "Cigarette in the cab, where policy forbids it."),
    ("No seatbelt", "Belt not worn once the vehicle is in motion."),
    ("Driver absent", "Seat occupancy check, so an unmanned moving cab is flagged."),
]

ADAS_EVENTS = [
    ("Forward collision warning", "Closing too fast on the vehicle ahead, warned in time to react."),
    ("Headway monitoring", "Following distance held too short for the speed being driven."),
    ("Lane departure", "Drifting out of lane without indicating."),
    ("Pedestrian detection", "A vulnerable road user in the path of the vehicle."),
]

# ----------------------------------------------------------------------
# Products. Category, name, image, one honest line about what it is for.
# No invented prices: every item asks for a fitted quote, because the
# price genuinely depends on vehicle and quantity.
# ----------------------------------------------------------------------
PRODUCTS = [
    ("Warning alarms", "NC-SP Programmable Alarm", "2024/06/25.png",
     "Programmable audible warning for reversing and manoeuvring, with a tone and volume set to suit the site."),
    ("Warning alarms", "NC-LTA Left Turn Alarm", "2024/06/24.png",
     "Spoken left-turn warning to alert cyclists and pedestrians at the nearside, a Progressive Safe System requirement."),
    ("Warning alarms", "TC-2000", "2024/06/23.png",
     "Compact warning unit for vehicles where space at the rear is tight."),
    ("Cables & accessories", "4 Pin Aviation Camera Extension Cable", "2024/06/22.png",
     "Shielded four-pin extension for camera runs along a chassis or into a trailer."),
    ("Vehicle video recorders", "NC-MVR 4CH HDD-GPS-4G-Hybrid", "2024/06/13.png",
     "Four-channel hard-disk recorder with GPS and 4G, for live view and recorded footage off the vehicle."),
    ("Vehicle video recorders", "NC-MVR 4CH SD-GPS-4G-Hybrid", "2024/06/15.png",
     "Four-channel SD-card recorder with GPS and 4G, for vehicles where a hard disk is not practical."),
    ("Vehicle video recorders", "NC-MVR 8CH HDD-GPS-4G-D1", "2024/06/17.png",
     "Eight-channel hard-disk recorder for rigids and artics needing full coverage around the vehicle."),
    ("Vehicle video recorders", "NC-MVR 8CH-GPS-4G-Hybrid", "2024/06/19.png",
     "Eight-channel hybrid recorder with GPS and 4G for larger camera counts."),
    ("Vehicle monitors", "NC-MON 7in 2 AV 1 Trigger Speaker Monitor", "2024/06/3.png",
     "Seven-inch in-cab monitor with two camera inputs and a trigger, for nearside and reversing views."),
    ("Vehicle monitors", "NC-MON 5in 2 Input 2 Trigger Speaker Monitor", "2024/06/2.png",
     "Five-inch in-cab monitor with two inputs and two triggers, for cabs where space is limited."),
    ("Vehicle cameras", "NC1C Tough Reverse Camera", "2024/05/12-3.png",
     "Armoured reversing camera built for tippers, skips and anything working off-road."),
    ("Vehicle cameras", "NC09 Front Compact Camera", "2024/05/11-4.png",
     "Small forward-facing camera for the front blind spot, discreet enough for a cab roofline."),
    ("Vehicle cameras", "NC-UEH09 Housing for Front Compact Camera", "2024/05/10-2.png",
     "Protective housing for the NC09 where the camera is exposed to spray and debris."),
    ("Vehicle cameras", "NC8IRA Metal Dome Audio Camera", "2024/05/9-3.png",
     "Metal dome camera with audio and infrared, for in-cab or load-area recording."),
    ("Vehicle cameras", "NC908-180 Mini 180 Degree Camera", "2024/05/8-2.png",
     "Wide 180-degree view from a single compact camera, covering a whole side in one feed."),
    ("Vehicle cameras", "NC7IR Metal Dome Camera", "2024/05/7-2.png",
     "Infrared metal dome camera for interiors and load areas with poor light."),
    ("Vehicle cameras", "NC906 Rugged Side Camera", "2024/05/6-3.png",
     "Side-mounted camera for the nearside blind spot, built to survive a working chassis."),
    ("Vehicle cameras", "NC906-180 Rugged Side Camera", "2024/05/5-1.png",
     "Rugged side camera with a 180-degree lens, covering kerb to cab in one view."),
    ("Vehicle cameras", "NCV6 Mini Bowknot Camera", "2024/05/4-1.png",
     "Miniature camera for tight mounting points where a standard body will not fit."),
    ("Telematic & tracking units", "NTT100 2-Wire Special Tracker", "2024/05/3.png",
     "Two-wire tracker for quick fitting where only power and ground are available."),
    ("Telematic & tracking units", "NTB204 Waterproof Special Tracker", "2024/05/6-2.png",
     "Sealed tracker for trailers, plant and anything mounted outside the cab."),
    ("Telematic & tracking units", "NTB641 Professional Tacho Tracker", "2024/05/4.png",
     "Tracker with tachograph integration, for remote download of driver cards and vehicle units."),
    ("Telematic & tracking units", "NTB120 Advanced ID Tracker", "2024/05/5.png",
     "Tracker with driver identification, so journeys are attributed to the person as well as the vehicle."),
    ("Telematic & tracking units", "NTB003 OBD Advanced Plug-in Tracker", "2024/05/2.png",
     "Plug-in OBD tracker for vans and cars, fitted in minutes with no wiring."),
    ("Telematic & tracking units", "NTB920 Compact 3-Wire Tracker", "2024/05/1.png",
     "Compact hard-wired tracker with ignition sensing, for a permanent discreet install."),
    ("Compliance packages", "Gold FORS Vehicle Safety Package", "2024/05/gold.png",
     "Equipment package specified against the FORS Gold requirements, supplied and fitted."),
    ("Compliance packages", "Silver FORS Vehicle Safety Package", "2024/05/silver.png",
     "Equipment package specified against the FORS Silver requirements, supplied and fitted."),
    ("Compliance packages", "Bronze FORS Vehicle Safety Package", "2024/05/bronze.png",
     "Entry-level FORS package covering the Bronze vehicle safety requirements."),
    ("Compliance packages", "Direct Vision Standard Compliance Package", "2024/05/DVS-KIT.png",
     "The complete Progressive Safe System kit: cameras, monitor, sensors, alarm and signage."),
]

CATEGORY_BLURB = {
    "Warning alarms": "Audible warnings for reversing and left turns, including the spoken "
                      "alarm the Progressive Safe System requires.",
    "Cables & accessories": "Extensions, harnesses and the parts that make an install tidy "
                            "and serviceable.",
    "Vehicle video recorders": "Four and eight channel recorders with GPS and 4G, so footage "
                               "can be pulled without going to the vehicle.",
    "Vehicle monitors": "In-cab screens sized for the space available, with the triggers that "
                        "switch view on reverse or indicate.",
    "Vehicle cameras": "Front, side, rear and interior cameras, including the wide-angle "
                       "nearside views DVS compliance depends on.",
    "Telematic & tracking units": "Hard-wired, plug-in and waterproof trackers, including a "
                                  "unit that handles remote tachograph download.",
    "Compliance packages": "Complete kits specified against DVS and the FORS standards, "
                           "supplied and fitted with the evidence pack.",
    "Proximity detection system": "Sensors that detect vulnerable road users alongside the "
                                  "vehicle and warn the driver in the cab.",
}

FAQS = [
    ("Which vehicles does the Direct Vision Standard apply to?",
     "Goods vehicles over 12 tonnes gross vehicle weight entering or operating in Greater "
     "London, at any hour of the day, every day of the year."),
    ("What happens if my vehicle is rated zero, one or two stars?",
     "It needs a Progressive Safe System fitted and a valid permit before it enters Greater "
     "London. Vehicles rated three stars and above need no modification."),
    ("What does the Progressive Safe System consist of?",
     "Camera monitoring covering the nearside blind spot, a moving-off information system, "
     "blind spot sensors with an in-cab warning, side under-run protection where it can be "
     "fitted, and external warning signage."),
    ("How much is the penalty for getting it wrong?",
     "£550 per day for a non-compliant heavy goods vehicle. It is charged per vehicle per day "
     "rather than once."),
    ("How long does an installation take?",
     "A typical Progressive Safe System fit is a single day per vehicle. We fit at your "
     "premises so the vehicle does not have to travel, and we work around your shift pattern "
     "where we can."),
    ("Do you supply the evidence needed for the permit application?",
     "Yes. The application needs photographic evidence of the fitted equipment, and we supply "
     "the installation documentation in the format TfL expects."),
    ("How often must tachograph data be downloaded?",
     "Driver cards at least every 28 days and vehicle units at least every 90. Miss one and "
     "the record has a gap in it that a DVSA examiner will find."),
    ("Do you fit outside London?",
     "Yes. Installation is nationwide and mobile, so the work happens at your depot rather "
     "than ours."),
    ("Can you work on a mixed fleet?",
     "Yes. Camera counts, sensor positions and monitor sizes differ by body type, so the kit "
     "is specified against each vehicle rather than one bundle sold to everyone."),
]
