# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('TkAgg') 

import math
import random
from datetime import timedelta, datetime, timezone
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button, Slider, TextBox

# =================================================================
# 1. DATA & TRAJECTORIES (Extracted from AIP Romania LRBS)
# =================================================================

def aip_to_dd(coord_str):
    direction = coord_str[-1]
    val = float(coord_str[:-1])
    d, m, s = int(val / 10000), int((val % 10000) / 100), val % 100
    dd = d + m / 60 + s / 3600
    return -dd if direction in ['S', 'W'] else dd

raw_points = {
    "ABORA": ("443307.934N", "0262026.961E"), "ABRUT": ("442700.924N", "0251059.398E"),
    "ADULI": ("442718.618N", "0255211.352E"), "BOGVI": ("444203.093N", "0263807.810E"),
    "BS071": ("442553.541N", "0254529.656E"), "BS072": ("442007.959N", "0254750.813E"),
    "BS073": ("442308.225N", "0260214.086E"), "BS074": ("442433.340N", "0260905.251E"),
    "BS075": ("442455.477N", "0261400.003E"), "BS251": ("443329.067N", "0262515.485E"),
    "BS252": ("443359.292N", "0263213.121E"), "BS253": ("443429.093N", "0263910.881E"),
    "BS257": ("442625.257N", "0261809.434E"), "BS258": ("442534.063N", "0261400.003E"),
    "BS259": ("441754.969N", "0253720.343E"), "DENAK": ("450008.205N", "0262608.489E"),
    "DILIM": ("443713.027N", "0265037.704E"), "DONOX": ("441105.174N", "0255423.878E"),
    "ESUXU": ("442730.793N", "0262606.479E"), "IDARU": ("443824.506N", "0265854.475E"),
    "IPRAS": ("444123.131N", "0262849.043E"), "ITVUK": ("442800.963N", "0263303.413E"),
    "IVDEK": ("442830.711N", "0264000.469E"), "LUTUP": ("442610.274N", "0263057.995E"),
    "NETUL": ("444143.375N", "0265842.826E"), "OBUGA": ("440632.436N", "0260539.380E"),
    "OKAGO": ("444748.779N", "0263419.568E"), "OSTAL": ("441640.502N", "0264622.377E"),
    "SORDU": ("440233.097N", "0252648.226E"), "TEVRO": ("442047.081N", "0253007.333E"),
    "TOBAG": ("442237.978N", "0264209.949E"), "TUMOP": ("441903.599N", "0261749.709E"),
    "TUTIX": ("441424.422N", "0253107.611E"), "UTIDI": ("441510.031N", "0261401.934E")
}
all_waypoints = {name: (aip_to_dd(lat), aip_to_dd(lon)) for name, (lat, lon) in raw_points.items()}

star_paths_25 = {
    "ABRUT": ["ABRUT", "TEVRO", "BS259", "BS073", "BS258", "BS257", "ESUXU", "ITVUK", "IVDEK", "BS253", "BS252", "BS251", "ABORA"],
    "DENAK": ["DENAK", "OKAGO", "BOGVI", "BS253", "BS252", "BS251", "ABORA"],
    "IDARU": ["IDARU", "DILIM", "BS253", "BS252", "BS251", "ABORA"],
    "NETUL": ["NETUL", "DILIM", "BS253", "BS252", "BS251", "ABORA"],
    "OBUGA": ["OBUGA", "UTIDI", "TUMOP", "ESUXU", "ITVUK", "IVDEK", "BS253", "BS252", "BS251", "ABORA"],
    "OSTAL": ["OSTAL", "TOBAG", "IVDEK", "BS253", "BS252", "BS251", "ABORA"],
    "SORDU": ["SORDU", "DONOX", "UTIDI", "TUMOP", "ESUXU", "ITVUK", "IVDEK", "BS253", "BS252", "BS251", "ABORA"]
}

star_paths_07 = {
    "DENAK": ["DENAK", "IPRAS", "LUTUP", "BS075", "BS074", "BS073", "BS072", "BS071", "ADULI"],
    "NETUL": ["NETUL", "DILIM", "LUTUP", "BS075", "BS074", "BS073", "BS072", "BS071", "ADULI"],
    "IDARU": ["IDARU", "DILIM", "LUTUP", "BS075", "BS074", "BS073", "BS072", "BS071", "ADULI"],
    "OSTAL": ["OSTAL", "LUTUP", "BS075", "BS074", "BS073", "BS072", "BS071", "ADULI"],
    "OBUGA": ["OBUGA", "DONOX", "TUTIX", "TEVRO", "BS071", "ADULI"],
    "SORDU": ["SORDU", "TUTIX", "TEVRO", "BS071", "ADULI"],
    "ABRUT": ["ABRUT", "TEVRO", "BS071", "ADULI"]
}

FLOW_GROUPS_25 = {
    "DENAK": "NORTH", "IDARU": "NORTH", "NETUL": "NORTH",  
    "OBUGA": "SOUTH", "SORDU": "SOUTH",                    
    "ABRUT": "WEST", "OSTAL": "EAST"                       
}

FLOW_GROUPS_07 = {
    "DENAK": "NORTH", "NETUL": "NORTH", "IDARU": "NORTH", "OSTAL": "NORTH", 
    "OBUGA": "SOUTH", "SORDU": "SOUTH", "ABRUT": "SOUTH"                    
}

WIND_DIR = random.randint(0, 359)
WIND_SPD = random.randint(0, 25)
ACTIVE_RWY = "07" if (WIND_DIR < 180 or WIND_DIR > 359) else "25"
ACTIVE_STAR_PATHS = star_paths_07 if ACTIVE_RWY == "07" else star_paths_25
ACTIVE_FLOW_GROUPS = FLOW_GROUPS_07 if ACTIVE_RWY == "07" else FLOW_GROUPS_25

STAR_CONSTRAINTS = {
    "DENAK": {"max_speed": 280, "max_alt": 240}, "NETUL": {"max_speed": 280, "max_alt": 240},
    "IDARU": {"max_speed": 280, "max_alt": 200}, "OSTAL": {"max_speed": 250, "max_alt": 180},
    "OBUGA": {"max_speed": 240, "max_alt": 160}, "SORDU": {"max_speed": 240, "max_alt": 160},
    "ABRUT": {"max_speed": 230, "max_alt": 150}, "IPRAS": {"max_speed": 250, "max_alt": 160},
    "DILIM": {"max_speed": 220, "max_alt": 160}, "DONOX": {"max_speed": 240, "max_alt": 150},
    "TUTIX": {"max_speed": 230, "max_alt": 120}, "LUTUP": {"max_speed": 220, "max_alt": 90},
    "TEVRO": {"max_speed": 210, "max_alt": 70}, "BS075": {"max_speed": 210, "max_alt": 80},
    "BS074": {"max_speed": 200, "max_alt": 70}, "BS073": {"max_speed": 190, "max_alt": 60},
    "BS072": {"max_speed": 180, "max_alt": 50}, "BS071": {"max_speed": 170, "max_alt": 40},
    "ADULI": {"max_speed": 160, "max_alt": 30},
    "BOGVI": {"max_speed": 220, "max_alt": 140}, "IVDEK": {"max_speed": 220, "max_alt": 120},
    "ESUXU": {"max_speed": 230, "max_alt": 130}, "TUMOP": {"max_speed": 240, "max_alt": 90},
    "BS253": {"max_speed": 210, "max_alt": 80}, "BS252": {"max_speed": 200, "max_alt": 60},
    "BS251": {"max_speed": 190, "max_alt": 40}, "ABORA": {"max_speed": 160, "max_alt": 30}
}

AC_CATEGORIES = {
    "Light": {"callsigns": ["WZZ", "BLU", "OHY", "FDB", "SVA"], "max_speed": 200, "min_speed": 140, "alt_range": (90, 150), "color": "#aaffaa", "marker": "^", "label": "L"},
    "Medium": {"callsigns": ["ROT", "TAR", "LOT", "AUA", "RYR", "EZY"], "max_speed": 250, "min_speed": 155, "alt_range": (150, 220), "color": "#00ff00", "marker": "s", "label": "M"},
    "Heavy": {"callsigns": ["DLH", "UAE", "BAW", "AFR", "KLM", "THY"], "max_speed": 280, "min_speed": 165, "alt_range": (200, 280), "color": "#ffff44", "marker": "D", "label": "H"},
}

# Wake separation matrix in Nautical Miles (NM)
WAKE_SEP_NM = {
    "Heavy": {"Heavy": 4.0, "Medium": 5.0, "Light": 6.0},
    "Medium": {"Heavy": 3.0, "Medium": 3.0, "Light": 5.0},
    "Light": {"Heavy": 3.0, "Medium": 3.0, "Light": 3.0},
}

SIM_START_UTC = datetime.now(timezone.utc)
last_landing_time_sec = -9999.0
last_landed_category = "Medium"
log_scroll_offset = 0
auto_scroll = True

global_last_spawn = 0
group_last_spawn = {}
active_go_around = False
go_around_eta = 0.0

# =================================================================
# 2. PHYSICS, MATH & FLIGHT LOGIC
# =================================================================

def calc_haversine(lat1, lon1, lat2, lon2):
    R = 3440.065
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def get_dist(p1, p2):
    lat1, lon1 = all_waypoints[p1]
    lat2, lon2 = all_waypoints[p2]
    return calc_haversine(lat1, lon1, lat2, lon2)

def project_coord(lat, lon, bearing_deg, dist_nm):
    R = 3440.065
    brng = math.radians(bearing_deg)
    lat1, lon1 = math.radians(lat), math.radians(lon)
    lat2 = math.asin(math.sin(lat1) * math.cos(dist_nm / R) + math.cos(lat1) * math.sin(dist_nm / R) * math.cos(brng))
    lon2 = lon1 + math.atan2(math.sin(brng) * math.sin(dist_nm / R) * math.cos(lat1),
                             math.cos(dist_nm / R) - math.sin(lat1) * math.sin(lat2))
    return math.degrees(lat2), math.degrees(lon2)

def get_bearing(lat1, lon1, lat2, lon2):
    dLon = math.radians(lon2 - lon1)
    y = math.sin(dLon) * math.cos(math.radians(lat2))
    x = math.cos(math.radians(lat1)) * math.sin(math.radians(lat2)) - math.sin(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.cos(dLon)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

def calculate_groundspeed(tas, track, wind_dir, wind_spd):
    wind_angle = math.radians(wind_dir - track)
    headwind = wind_spd * math.cos(wind_angle)
    return max(100.0, tas - headwind)

class Flight:
    def __init__(self, entry_point, start_time_sec):
        self.category = random.choices(["Light", "Medium", "Heavy"], weights=[0.20, 0.50, 0.30])[0]
        cat = AC_CATEGORIES[self.category]
        self.callsign = f"{random.choice(cat['callsigns'])}{random.randint(100, 999)}"
        self.max_speed = cat["max_speed"]
        self.min_speed = cat["min_speed"]
        self.point = entry_point
        self.is_in_conflict = False
        
        self.speed = float(self.max_speed)
        self.current_gs = self.max_speed
        self.tactical_speed_cap = 999.0 

        alt_lo, alt_hi = cat["alt_range"]
        entry_max_alt = STAR_CONSTRAINTS.get(entry_point, {}).get("max_alt", alt_hi)
        self.alt = min(random.randint(alt_lo, alt_hi), entry_max_alt)

        self.route_names = ACTIVE_STAR_PATHS[entry_point]
        self.route_coords = [all_waypoints[pt] for pt in self.route_names]
        self.total_dist = sum(
            calc_haversine(self.route_coords[i][0], self.route_coords[i][1], self.route_coords[i + 1][0],
                           self.route_coords[i + 1][1]) for i in range(len(self.route_coords) - 1))

        self.seg_cum_dists = []
        d = 0.0
        for i in range(len(self.route_coords) - 1):
            d += calc_haversine(self.route_coords[i][0], self.route_coords[i][1], self.route_coords[i + 1][0],
                                self.route_coords[i + 1][1])
            self.seg_cum_dists.append(d)

        self.route_alts = [self.alt]
        for wp in self.route_names[1:]:
            prev = self.route_alts[-1]
            star_max = STAR_CONSTRAINTS.get(wp, {}).get("max_alt", prev)
            self.route_alts.append(min(prev, star_max))

        possible_holds = ["LUTUP", "TEVRO", "DENAK", "NETUL", "IDARU", "OSTAL", "TUMOP"]
        self.hold_pt = self.route_names[-2] 
        for wp in self.route_names:
            if wp in possible_holds:
                self.hold_pt = wp
                break

        self.dist_to_hold = 0.0
        for i in range(len(self.route_names) - 1):
            if self.route_names[i] == self.hold_pt: break
            self.dist_to_hold += get_dist(self.route_names[i], self.route_names[i + 1])

        self.dist_traveled = 0.0
        self.current_alt = float(self.alt)
        
        self.status = "Cleared"
        self.needs_hold = False
        self.orbit_progress = 0.0
        self.orbit_center = None 
        
        self.assigned_sta_sec = 0.0
        self.unimpeded_ata = 0.0 
        self.active = False
        self.finished = False

        self.start_time = start_time_sec
        self.entry_time_utc = SIM_START_UTC + timedelta(seconds=self.start_time)
        
        self.original_eta_sec = self.start_time + ((self.total_dist / self.max_speed) * 3600)
        self.original_eta_str = (SIM_START_UTC + timedelta(seconds=self.original_eta_sec)).strftime('%H:%M:%S')
        self.arrival_time_str = ""
        self.delay_str = ""

        self.ga_path = []
        self.ga_total_dist = 0.0
        self.ga_dist_traveled = 0.0

    @property
    def dist_rem(self):
        if self.status == "Go-Around":
            return self.ga_total_dist - self.ga_dist_traveled
        return self.total_dist - self.dist_traveled

    def get_coords(self):
        if self.status == "Holding":
            c_lat, c_lon = all_waypoints[self.hold_pt]
            r_deg = 0.03
            progress_rad = ((self.orbit_progress % 240.0) / 240.0) * 2 * math.pi
            if self.hold_pt in ["TEVRO", "TUMOP"]:
                return (c_lat + r_deg * math.sin(progress_rad), c_lon + r_deg * math.cos(progress_rad) * 1.4)
            else:
                return (c_lat + r_deg * math.sin(-progress_rad), c_lon + r_deg * math.cos(-progress_rad) * 1.4)

        active_path = self.ga_path if self.status == "Go-Around" else self.route_coords
        active_dist = self.ga_dist_traveled if self.status == "Go-Around" else self.dist_traveled

        accumulated_dist = 0.0
        for i in range(len(active_path) - 1):
            p1, p2 = active_path[i], active_path[i + 1]
            seg_len = calc_haversine(p1[0], p1[1], p2[0], p2[1])
            if accumulated_dist + seg_len >= active_dist:
                frac = (active_dist - accumulated_dist) / max(seg_len, 0.0001)
                return (p1[0] + (p2[0] - p1[0]) * frac, p1[1] + (p2[1] - p1[1]) * frac)
            accumulated_dist += seg_len
        return active_path[-1]

    def get_current_track(self):
        current_coords = self.get_coords()
        active_path = self.ga_path if self.status == "Go-Around" else self.route_coords
        active_dist = self.ga_dist_traveled if self.status == "Go-Around" else self.dist_traveled
        
        accumulated_dist = 0.0
        for i in range(len(active_path) - 1):
            p1, p2 = active_path[i], active_path[i + 1]
            seg_len = calc_haversine(p1[0], p1[1], p2[0], p2[1])
            if accumulated_dist + seg_len >= active_dist:
                return get_bearing(current_coords[0], current_coords[1], p2[0], p2[1])
            accumulated_dist += seg_len
        return get_bearing(current_coords[0], current_coords[1], active_path[-1][0], active_path[-1][1])

    def get_next_wp_constraint(self):
        for i, cum_d in enumerate(self.seg_cum_dists):
            if self.dist_traveled < cum_d:
                next_wp = self.route_names[i + 1]
                c = STAR_CONSTRAINTS.get(next_wp, {})
                return c.get("max_speed", self.max_speed), c.get("max_alt", 30)
        return 160, 30

    def get_target_alt(self):
        accumulated = 0.0
        for i in range(len(self.route_coords) - 1):
            seg = calc_haversine(self.route_coords[i][0], self.route_coords[i][1], self.route_coords[i + 1][0], self.route_coords[i + 1][1])
            if self.dist_traveled <= accumulated + seg:
                frac = (self.dist_traveled - accumulated) / max(seg, 0.0001)
                return self.route_alts[i] + frac * (self.route_alts[i + 1] - self.route_alts[i])
            accumulated += seg
        return self.route_alts[-1]

    def trigger_go_around(self):
        self.status = "Go-Around"
        self.speed = min(180.0, self.max_speed)
        self.current_alt = 25

        threshold = "ABORA" if ACTIVE_RWY == "25" else "ADULI"
        c_lat, c_lon = all_waypoints[threshold]
        rwy_hdg = 250 if ACTIVE_RWY == "25" else 70

        pt1 = project_coord(c_lat, c_lon, rwy_hdg, 4.0) 
        pt2 = project_coord(pt1[0], pt1[1], (rwy_hdg + 90) % 360, 4.0) 
        pt3 = project_coord(pt2[0], pt2[1], (rwy_hdg + 180) % 360, 10.0) 
        pt4 = project_coord(pt3[0], pt3[1], (rwy_hdg + 270) % 360, 4.0) 

        self.ga_path = [(c_lat, c_lon), pt1, pt2, pt3, pt4, (c_lat, c_lon)]
        self.ga_total_dist = sum(calc_haversine(self.ga_path[i][0], self.ga_path[i][1], self.ga_path[i + 1][0], self.ga_path[i + 1][1]) for i in range(len(self.ga_path) - 1))
        self.ga_dist_traveled = 0.0

    def get_earliest_ttg(self, wind_dir, wind_spd):
        d = self.dist_rem
        t = 0.0
        track = self.get_current_track()
        
        # EXTENDED DECELERATION GATES
        if d > 35.0:
            d_seg = d - 35.0
            gs = calculate_groundspeed(self.max_speed, track, wind_dir, wind_spd)
            t += (d_seg / max(gs, 1)) * 3600
            d = 35.0
        if d > 25.0:
            d_seg = d - 25.0
            gs = calculate_groundspeed(min(self.max_speed, 210.0), track, wind_dir, wind_spd)
            t += (d_seg / max(gs, 1)) * 3600
            d = 25.0
        if d > 16.0:
            d_seg = d - 16.0
            gs = calculate_groundspeed(min(self.max_speed, 180.0), track, wind_dir, wind_spd)
            t += (d_seg / max(gs, 1)) * 3600
            d = 16.0
        if d > 0.0:
            gs = calculate_groundspeed(min(self.max_speed, 160.0), track, wind_dir, wind_spd)
            t += (d / max(gs, 1)) * 3600
            
        return t

    def get_latest_ttg(self, wind_dir, wind_spd):
        d = self.dist_rem
        t = 0.0
        track = self.get_current_track()
        
        gs_min = calculate_groundspeed(self.min_speed, track, wind_dir, wind_spd)
        if d > 16.0:
            d_seg = d - 16.0
            t += (d_seg / max(gs_min, 1)) * 3600
            d = 16.0
        if d > 0.0:
            t += (d / max(gs_min, 1)) * 3600
        return t

    def get_ttg_sec(self):
        if self.status == "Go-Around":
            return ((self.ga_total_dist - self.ga_dist_traveled) / max(self.current_gs, 1)) * 3600
        ttg = ((self.total_dist - self.dist_traveled) / max(self.current_gs, 1)) * 3600
        if self.status == "Holding":
            ttg += self.orbit_progress if self.orbit_progress > 0 else 0
        return ttg

    def update_pos(self, dt_hours, current_sim_time, actual_dt_sec):
        global last_landing_time_sec, last_landed_category
        if not self.active or self.finished: return

        time_to_sta = self.assigned_sta_sec - current_sim_time
        dist_rem = self.dist_rem
        
        track = self.get_current_track()
        wind_angle = math.radians(WIND_DIR - track)
        headwind = WIND_SPD * math.cos(wind_angle)

        if self.status == "Go-Around":
            self.speed = min(self.speed, self.tactical_speed_cap)
            self.speed = max(self.speed, self.min_speed) 
            
            self.current_gs = calculate_groundspeed(self.speed, track, WIND_DIR, WIND_SPD)
            step = self.current_gs * dt_hours
            self.ga_dist_traveled += step
            
            if self.ga_dist_traveled >= self.ga_total_dist:
                required_dist_nm = WAKE_SEP_NM.get(last_landed_category, {}).get(self.category, 3.0)
                req_wake_time = (required_dist_nm / 160.0) * 3600.0
                if current_sim_time - last_landing_time_sec < req_wake_time:
                    self.trigger_go_around()
                else:
                    self.land_aircraft(current_sim_time)
            return

        if self.status == "Holding":
            self.orbit_progress += actual_dt_sec
            target_hold_alt = STAR_CONSTRAINTS.get(self.hold_pt, {}).get("max_alt", 70)
            if self.current_alt > target_hold_alt:
                self.current_alt = max(target_hold_alt, self.current_alt - 15 * dt_hours)

            flying_ttg = self.get_earliest_ttg(WIND_DIR, WIND_SPD)
            if time_to_sta <= flying_ttg + 3.0: 
                self.status = "Cleared"
                self.needs_hold = False
            return

        star_max_speed, _ = self.get_next_wp_constraint()
        effective_max = min(self.max_speed, star_max_speed, self.tactical_speed_cap)

        # EXTENDED ILS LOCK
        if dist_rem <= 16.0:
            self.speed = min(160.0, self.tactical_speed_cap) 
            self.status = "Conflict" if self.is_in_conflict else "ILS Lock"
            self.current_gs = calculate_groundspeed(self.speed, track, WIND_DIR, WIND_SPD)
            self.dist_traveled += self.current_gs * dt_hours
            if self.dist_traveled >= self.total_dist:
                required_dist_nm = WAKE_SEP_NM.get(last_landed_category, {}).get(self.category, 3.0)
                req_wake_time = (required_dist_nm / 160.0) * 3600.0
                if current_sim_time - last_landing_time_sec < req_wake_time:
                    self.trigger_go_around()
                    self.dist_traveled = self.total_dist
                else:
                    self.land_aircraft(current_sim_time)
            return

        # EXTENDED SPEED GATES
        if dist_rem <= 25.0:
            effective_max = min(effective_max, 180.0)
            # ANTI YO-YO
            if self.speed < effective_max:
                effective_max = min(effective_max, self.speed + 2.0)
        elif dist_rem < 35.0:
            effective_max = min(effective_max, 210.0)

        delay_assigned = self.assigned_sta_sec - self.unimpeded_ata
        
        if delay_assigned <= 2.0: 
            req_gs = effective_max - headwind
        elif time_to_sta > 0.001 and dist_rem > 0.001: 
            req_gs = dist_rem / (time_to_sta / 3600.0)
        else:
            req_gs = effective_max - headwind

        req_tas = req_gs + headwind
        rounded_req_tas = round(req_tas / 5.0) * 5.0

        if abs(rounded_req_tas - self.speed) >= 5.0:
            self.speed = max(self.min_speed, min(effective_max, rounded_req_tas))

        if self.is_in_conflict:
            self.status = "Conflict"
        elif self.speed >= effective_max - 5.0:
            self.status = "Cleared"
        else:
            self.status = "Spd Ctrl"

        self.current_gs = calculate_groundspeed(self.speed, track, WIND_DIR, WIND_SPD)
        step = self.current_gs * dt_hours

        max_absorbable_delay_sec = self.get_latest_ttg(WIND_DIR, WIND_SPD) - self.get_earliest_ttg(WIND_DIR, WIND_SPD)
        delay_needed = self.assigned_sta_sec - (current_sim_time + self.get_earliest_ttg(WIND_DIR, WIND_SPD))

        if delay_needed > (max_absorbable_delay_sec * 0.7) + 15.0 and self.dist_traveled <= self.dist_to_hold:
            self.needs_hold = True

        if self.needs_hold and self.dist_traveled <= self.dist_to_hold <= self.dist_traveled + step:
            self.dist_traveled = self.dist_to_hold
            self.status = "Holding"
            self.orbit_progress = 0.0
            return

        self.dist_traveled += step

        if self.dist_traveled >= self.total_dist:
            required_dist_nm = WAKE_SEP_NM.get(last_landed_category, {}).get(self.category, 3.0)
            req_wake_time = (required_dist_nm / 160.0) * 3600.0
            if current_sim_time - last_landing_time_sec < req_wake_time:
                self.trigger_go_around()
                self.dist_traveled = self.total_dist
            else:
                self.land_aircraft(current_sim_time)

        if self.status not in ["Holding", "Go-Around"]:
            self.current_alt = self.get_target_alt()

    def land_aircraft(self, current_sim_time):
        global last_landing_time_sec, last_landed_category
        self.finished = True
        self.status = "Landed"
        last_landing_time_sec = current_sim_time
        last_landed_category = self.category

        arrival_dt = SIM_START_UTC + timedelta(seconds=int(current_sim_time))
        self.arrival_time_str = arrival_dt.strftime('%H:%M:%S')

        delay_sec = current_sim_time - self.original_eta_sec
        if delay_sec > 60:
            mins, secs = divmod(int(delay_sec), 60)
            self.delay_str = f"+{mins}m{secs:02d}s"
        elif delay_sec < -60:
            mins, secs = divmod(int(abs(delay_sec)), 60)
            self.delay_str = f"-{mins}m{secs:02d}s"
        else:
            self.delay_str = "ON TIME"

# =================================================================
# 3. INTERACTIVE UI SETUP
# =================================================================

flights_list = []
arrival_history = []
sim_running = False
sim_paused = False
sim_time = 0

fig = plt.figure(figsize=(16, 9), facecolor='#050505')
plt.style.use('dark_background')
fig.canvas.manager.set_window_title("ATC Radar Simulator - Sector Freeze & NM Wake")
plt.subplots_adjust(bottom=0.2, top=0.95, left=0.05, right=0.95)

ax_radar = plt.subplot2grid((2, 3), (0, 0), colspan=2, rowspan=2)
ax_seq = plt.subplot2grid((2, 3), (0, 2))
ax_log = plt.subplot2grid((2, 3), (1, 2))

ax_box_wdir = plt.axes([0.05, 0.10, 0.05, 0.03], facecolor='#222222')
txt_wdir = TextBox(ax_box_wdir, 'WIND ° ', initial=str(WIND_DIR), color='#333333', hovercolor='#555555')
txt_wdir.label.set_color('white')
txt_wdir.text_disp.set_color('white')

ax_box_wspd = plt.axes([0.05, 0.05, 0.05, 0.03], facecolor='#222222')
txt_wspd = TextBox(ax_box_wspd, 'KT ', initial=str(WIND_SPD), color='#333333', hovercolor='#555555')
txt_wspd.label.set_color('white')
txt_wspd.text_disp.set_color('white')


ax_slider_flights = plt.axes([0.22, 0.1, 0.18, 0.03], facecolor='#222222')
slider_flights = Slider(ax_slider_flights, 'Capacity', 5, 20, valinit=8, valstep=1, valfmt='%0.0f')
slider_flights.label.set_color('white')
slider_flights.valtext.set_color('white')

ax_slider_speed = plt.axes([0.22, 0.05, 0.18, 0.03], facecolor='#222222')
slider_speed = Slider(ax_slider_speed, 'Sim Speed', 1.0, 60.0, valinit=10.0, valstep=1, valfmt='%0.0fx')
slider_speed.label.set_color('white')
slider_speed.valtext.set_color('white')

ax_btn_start = plt.axes([0.45, 0.05, 0.08, 0.08])
btn_start = Button(ax_btn_start, 'Start Sim', color='#2ca02c', hovercolor='#98df8a')

ax_btn_pause = plt.axes([0.55, 0.05, 0.08, 0.08])
btn_pause = Button(ax_btn_pause, 'Pause', color='#ff7f0e', hovercolor='#ffbc79')

pan_active = False
pan_start_x = None
pan_start_y = None

def on_scroll(event):
    if event.inaxes == ax_radar:
        scale_factor = 0.85 if event.button == 'up' else 1.15
        xdata, ydata = event.xdata, event.ydata
        if xdata is None or ydata is None: return
        
        xlim = ax_radar.get_xlim()
        ylim = ax_radar.get_ylim()
        xrange = xlim[1] - xlim[0]
        yrange = ylim[1] - ylim[0]
        
        new_xrange = xrange * scale_factor
        new_yrange = yrange * scale_factor
        
        rel_x = (xdata - xlim[0]) / xrange
        rel_y = (ydata - ylim[0]) / yrange
        
        ax_radar.set_xlim(xdata - new_xrange * rel_x, xdata + new_xrange * (1 - rel_x))
        ax_radar.set_ylim(ydata - new_yrange * rel_y, ydata + new_yrange * (1 - rel_y))
        plt.draw()

def on_press(event):
    global pan_active, pan_start_x, pan_start_y
    if event.button == 1 and event.inaxes == ax_radar:
        pan_active = True
        pan_start_x = event.xdata
        pan_start_y = event.ydata

def on_release(event):
    global pan_active
    pan_active = False

def on_motion(event):
    global pan_start_x, pan_start_y, pan_active
    if pan_active and event.inaxes == ax_radar and pan_start_x is not None:
        dx = event.xdata - pan_start_x
        dy = event.ydata - pan_start_y
        xlim = ax_radar.get_xlim()
        ylim = ax_radar.get_ylim()
        
        ax_radar.set_xlim(xlim[0] - dx, xlim[1] - dx)
        ax_radar.set_ylim(ylim[0] - dy, ylim[1] - dy)
        plt.draw()

fig.canvas.mpl_connect('scroll_event', on_scroll)
fig.canvas.mpl_connect('button_press_event', on_press)
fig.canvas.mpl_connect('button_release_event', on_release)
fig.canvas.mpl_connect('motion_notify_event', on_motion)

ax_btn_up = plt.axes([0.92, 0.52, 0.03, 0.03], facecolor='#222222')
btn_scroll_up = Button(ax_btn_up, '▲ UP', color='#333333', hovercolor='#555555')
btn_scroll_up.label.set_color('white')
btn_scroll_up.label.set_fontsize(8)

ax_btn_dn = plt.axes([0.92, 0.48, 0.03, 0.03], facecolor='#222222')
btn_scroll_dn = Button(ax_btn_dn, '▼ DN', color='#333333', hovercolor='#555555')
btn_scroll_dn.label.set_color('white')
btn_scroll_dn.label.set_fontsize(8)

def start_sim(event):
    global flights_list, arrival_history, sim_running, sim_paused, sim_time
    global last_landing_time_sec, last_landed_category, log_scroll_offset, auto_scroll
    global WIND_DIR, WIND_SPD, ACTIVE_RWY, ACTIVE_STAR_PATHS, SIM_START_UTC
    global group_last_spawn, global_last_spawn, ACTIVE_FLOW_GROUPS
    global active_go_around, go_around_eta

    SIM_START_UTC = datetime.now(timezone.utc)

    try: 
        val = txt_wdir.text.strip()
        WIND_DIR = int(val) if val else random.randint(0, 359)
    except ValueError: WIND_DIR = random.randint(0, 359)
    
    try: 
        val = txt_wspd.text.strip()
        WIND_SPD = int(val) if val else random.randint(0, 25)
    except ValueError: WIND_SPD = random.randint(0, 25)

    txt_wdir.set_val(str(WIND_DIR))
    txt_wspd.set_val(str(WIND_SPD))

    ACTIVE_RWY = "07" if (WIND_DIR < 180 or WIND_DIR > 359) else "25"
    ACTIVE_STAR_PATHS = star_paths_07 if ACTIVE_RWY == "07" else star_paths_25
    ACTIVE_FLOW_GROUPS = FLOW_GROUPS_07 if ACTIVE_RWY == "07" else FLOW_GROUPS_25

    group_last_spawn = {g: 0 for g in set(ACTIVE_FLOW_GROUPS.values())}
    global_last_spawn = 0
    active_go_around = False
    go_around_eta = 0.0
    
    num_flights = int(slider_flights.val)
    flights_list = []
    
    for i in range(num_flights):
        pt = random.choice(list(ACTIVE_STAR_PATHS.keys()))
        grp = ACTIVE_FLOW_GROUPS[pt]
        
        base_delay = 0 if i == 0 else random.randint(120, 150)
        spawn_t = max(global_last_spawn + base_delay, group_last_spawn[grp] + random.randint(240, 300))
        
        global_last_spawn = spawn_t
        group_last_spawn[grp] = spawn_t
        flights_list.append(Flight(pt, spawn_t))

    arrival_history = []
    sim_time = 0
    last_landing_time_sec = -9999.0
    last_landed_category = "Medium"
    log_scroll_offset = 0
    auto_scroll = True
    sim_running = True
    sim_paused = False
    btn_pause.label.set_text('Pause')
    btn_pause.color = '#ff7f0e'
    
    ax_radar.set_xlim(25.0, 27.2)
    ax_radar.set_ylim(44.0, 45.2)
    plt.draw()

btn_start.on_clicked(start_sim)

def toggle_pause(event):
    global sim_paused, sim_running
    if not sim_running: return
    sim_paused = not sim_paused
    if sim_paused:
        btn_pause.label.set_text('Resume')
        btn_pause.color = '#1f77b4'
    else:
        btn_pause.label.set_text('Pause')
        btn_pause.color = '#ff7f0e'
    plt.draw()

btn_pause.on_clicked(toggle_pause)

def do_scroll_up(event):
    global log_scroll_offset, auto_scroll
    auto_scroll = False
    log_scroll_offset = max(0, log_scroll_offset - 5)
    plt.draw()

def do_scroll_dn(event):
    global log_scroll_offset, auto_scroll
    max_offset = max(0, len(arrival_history) - 15)
    if log_scroll_offset + 5 >= max_offset:
        log_scroll_offset = max_offset
        auto_scroll = True
    else:
        log_scroll_offset += 5
        auto_scroll = False
    plt.draw()

btn_scroll_up.on_clicked(do_scroll_up)
btn_scroll_dn.on_clicked(do_scroll_dn)

def update(frame):
    global sim_time, sim_running, sim_paused, flights_list
    global global_last_spawn, group_last_spawn
    global active_go_around, go_around_eta

    if not sim_running: return
    if not sim_paused:
        
        dt_sec = 0.1 
        actual_dt_sec = dt_sec * slider_speed.val
        actual_dt_hours = actual_dt_sec / 3600
        sim_time += actual_dt_sec

        flights_list = [f for f in flights_list if not f.finished]

        if len(flights_list) < int(slider_flights.val):
            pt = random.choice(list(ACTIVE_STAR_PATHS.keys()))
            grp = ACTIVE_FLOW_GROUPS[pt]
            
            spawn_t = max(sim_time + random.randint(120, 150),
                          global_last_spawn + random.randint(120, 160),
                          group_last_spawn[grp] + random.randint(240, 300))
            
            global_last_spawn = spawn_t
            group_last_spawn[grp] = spawn_t
            flights_list.append(Flight(pt, spawn_t))

        active_f = [f for f in flights_list if f.active]
        
        for f in active_f:
            f.tactical_speed_cap = 999.0
            if f.status == "Conflict":
                f.status = "Cleared"
            f.is_in_conflict = False

        for f in active_f:
            f.unimpeded_ata = sim_time + f.get_earliest_ttg(WIND_DIR, WIND_SPD)

        
        active_f.sort(key=lambda x: x.dist_rem)
        
        
        def get_wake_time_sec(lead_cat, trail_cat):
            dist_nm = WAKE_SEP_NM.get(lead_cat, {}).get(trail_cat, 3.0)
            return (dist_nm / 160.0) * 3600.0
        
        for i in range(len(active_f)):
            for j in range(i + 1, len(active_f)):
                f_lead = active_f[i]
                f_trail = active_f[j]
                
                if ACTIVE_FLOW_GROUPS[f_lead.point] == ACTIVE_FLOW_GROUPS[f_trail.point]:
                    min_sep = get_wake_time_sec(f_lead.category, f_trail.category) + 40.0 
                    f_trail.unimpeded_ata = max(f_trail.unimpeded_ata, f_lead.unimpeded_ata + min_sep)

        # ================================================================
        # 3. AMAN SCHEDULER: 4-TIER PRIORITY + GLOBAL SECTOR FREEZE
        # ================================================================
        
        active_go_around = False
        go_around_eta = 0.0
        
        for f in active_f:
            if f.status == "Go-Around":
                active_go_around = True
                go_around_eta = f.unimpeded_ata
                break

        def get_aman_priority(flight):
            base_eta = flight.unimpeded_ata
            if flight.dist_traveled > flight.dist_to_hold:
                return base_eta - 10000.0 # 1. COMMITTED
            elif flight.status == "Go-Around":
                return base_eta - 5000.0  # 2. VIP GO-AROUND
            elif flight.status == "Holding":
                return base_eta - 2500.0  # 3. HOLDING 
            else:
                return base_eta           # 4. FLEXIBLE
                
        active_f.sort(key=get_aman_priority)
        
        scheduled_slots = []
        COMPRESSION_BUFFER = 40.0 
        
        for f in active_f:
            req_time_behind_last = get_wake_time_sec(last_landed_category, f.category)
            candidate_sta = max(f.unimpeded_ata, last_landing_time_sec + req_time_behind_last + COMPRESSION_BUFFER)
            
            # THE SECTOR FREEZE LOGIC
            if active_go_around and f.status != "Go-Around" and f.dist_traveled <= f.dist_to_hold:
                safe_time_after_ga = go_around_eta + 180.0 
                candidate_sta = max(candidate_sta, safe_time_after_ga)

            valid_sta_found = False
            failsafe_counter = 0 
            
            while not valid_sta_found and failsafe_counter < 50:
                failsafe_counter += 1
                conflict = False
                scheduled_slots.sort(key=lambda x: x['sta'])
                
                for slot in scheduled_slots:
                    if candidate_sta < slot['sta']:
                        sep_before = get_wake_time_sec(f.category, slot['cat']) + COMPRESSION_BUFFER
                        if slot['sta'] - candidate_sta < sep_before:
                            conflict = True
                            candidate_sta = slot['sta'] + get_wake_time_sec(slot['cat'], f.category) + COMPRESSION_BUFFER
                            break
                    else:
                        sep_after = get_wake_time_sec(slot['cat'], f.category) + COMPRESSION_BUFFER
                        if candidate_sta - slot['sta'] < sep_after:
                            conflict = True
                            candidate_sta = slot['sta'] + sep_after
                            break
                if not conflict:
                    valid_sta_found = True
            
            if failsafe_counter >= 50 and len(scheduled_slots) > 0:
                last_slot = scheduled_slots[-1]
                candidate_sta = last_slot['sta'] + get_wake_time_sec(last_slot['cat'], f.category) + COMPRESSION_BUFFER
                    
            f.assigned_sta_sec = candidate_sta
            scheduled_slots.append({'flight': f, 'sta': candidate_sta, 'cat': f.category})

        # ================================================================
        # 4. SCUTUL RADAR TACTIC (Ghosting, Anti Catch-Up & O(N²))
        # ================================================================
        
        for f in active_f:
            time_since_landing = sim_time - last_landing_time_sec
            required_dist_nm = WAKE_SEP_NM.get(last_landed_category, {}).get(f.category, 3.0)
            req_wake_time = (required_dist_nm / 160.0) * 3600.0
            
            if time_since_landing < req_wake_time:
                time_left_for_wake = req_wake_time - time_since_landing
                min_safe_dist_ghost = (time_left_for_wake / 3600.0) * max(f.speed, 140.0)
                
                if f.dist_rem < min_safe_dist_ghost + 2.0:
                    f.tactical_speed_cap = min(f.tactical_speed_cap, f.min_speed + 10)
                if f.dist_rem < min_safe_dist_ghost:
                    f.is_in_conflict = True
                    f.tactical_speed_cap = min(f.tactical_speed_cap, f.min_speed)

        physical_sort = sorted(active_f, key=lambda x: x.dist_rem)
        
        for i in range(len(physical_sort)):
            for j in range(i + 1, len(physical_sort)):
                f_lead = physical_sort[i]
                f_trail = physical_sort[j]
                
                if f_lead.status in ["Holding"] or f_trail.status in ["Holding"]:
                    continue

                lat1, lon1 = f_lead.get_coords()
                lat2, lon2 = f_trail.get_coords()
                dist_nm = calc_haversine(lat1, lon1, lat2, lon2)
                
                min_safe_dist = WAKE_SEP_NM.get(f_lead.category, {}).get(f_trail.category, 3.0)
                
                
                extended_warning = min_safe_dist + 6.0 
                
                if dist_nm < extended_warning: 
                    if f_trail.status not in ["Go-Around"]:
                        f_trail.tactical_speed_cap = min(f_trail.tactical_speed_cap, f_lead.speed)
                        
                        if dist_nm < min_safe_dist:
                            f_trail.is_in_conflict = True 
                            f_lead.is_in_conflict = True 
                            f_trail.tactical_speed_cap = min(f_trail.tactical_speed_cap, f_trail.min_speed)

        for f in flights_list:
            if not f.active and sim_time >= f.start_time:
                f.active = True

            was_finished = f.finished
            f.update_pos(actual_dt_hours, sim_time, actual_dt_sec)
            if f.finished and not was_finished:
                arrival_history.append(f)

    # ==============================================================
    # DRAW
    # ==============================================================
    xlim = ax_radar.get_xlim()
    ylim = ax_radar.get_ylim()
    
    ax_radar.clear()
    ax_seq.clear()
    ax_log.clear()
    ax_seq.axis('off')
    ax_log.axis('off')

    ax_radar.set_facecolor('#050505')

    center_point = "ABORA" if ACTIVE_RWY == "25" else "ADULI"
    center = all_waypoints[center_point]

    for r in [10, 20, 30, 40, 50]:
        ax_radar.add_artist(
            plt.Circle((center[1], center[0]), r / 60, color='lime', fill=False, alpha=0.1, linestyle='--'))

    active_wps = set(pt for path in ACTIVE_STAR_PATHS.values() for pt in path)
    active_holds = ["LUTUP", "TEVRO", "DENAK", "NETUL", "IDARU", "OSTAL", "TUMOP"]
    
    for name, (lat, lon) in all_waypoints.items():
        if name not in active_wps: continue

        if name in ["ADULI", "ABORA"]:
            ax_radar.plot(lon, lat, marker='o', color='lime', markersize=5, zorder=3)
            ax_radar.text(lon, lat + 0.02, name, color='lime', alpha=0.9, fontsize=7, ha='center')
        else:
            ax_radar.plot(lon, lat, marker='+', color='lime', markersize=3, alpha=0.4, zorder=2)
            if name in active_holds:
                ax_radar.text(lon, lat + 0.02, name, color='lime', alpha=0.6, fontsize=7, ha='center')

    for name, path in ACTIVE_STAR_PATHS.items():
        p_coords = [all_waypoints[pt] for pt in path]
        ax_radar.plot([c[1] for c in p_coords], [c[0] for c in p_coords], color='lime', alpha=0.1, linewidth=1,
                      linestyle=':', zorder=1)

    for f in flights_list:
        if f.active and not f.finished:
            lat, lon = f.get_coords()
            
            if f.status == "Conflict":
                blip_color = '#ff3333'
            elif f.status == "Go-Around":
                blip_color = '#ff00ff'
            else:
                blip_color = '#00ff00'

            ax_radar.scatter(lon, lat, color=blip_color, marker='s', s=15, alpha=0.8, zorder=4)
            sts_label = f"\n*{f.status}*" if f.status in ["Holding", "Go-Around", "Conflict"] else ""
            label = f"{f.callsign}\n{int(f.speed):03}kt FL{int(f.current_alt):03}{sts_label}"
            
            ax_radar.text(lon + 0.015, lat + 0.015, label, color=blip_color, fontsize=8, family='monospace', zorder=5)
            
            if f.status == "Go-Around":
                 ga_coords = f.ga_path
                 ax_radar.plot([c[1] for c in ga_coords], [c[0] for c in ga_coords], color=blip_color, alpha=0.2, linewidth=1, linestyle='--')

    if xlim != (0.0, 1.0):
        ax_radar.set_xlim(xlim)
        ax_radar.set_ylim(ylim)
    else:
        ax_radar.set_xlim(25.0, 27.2)
        ax_radar.set_ylim(44.0, 45.2)
        
    ax_radar.set_aspect('equal')

    current_utc = SIM_START_UTC + timedelta(seconds=int(sim_time))
    ax_radar.set_title(
        f"BANEASA RADAR (LRBS) – {current_utc.strftime('%H:%M:%S')} UTC | RWY {ACTIVE_RWY} | WIND {WIND_DIR:03d}° / {WIND_SPD} KT\n"
        f"DRAG MOUSE TO PAN",
        color='lime', fontsize=9)
    ax_radar.grid(True, color='#224422', linestyle=':', linewidth=0.5)
    ax_radar.tick_params(axis='both', colors='gray', labelsize=8)

    # --- AMAN SEQUENCE BOARD --------------------------------------
    active_f_display = sorted([f for f in flights_list if f.active and not f.finished],
                              key=lambda x: x.assigned_sta_sec)

    ax_seq.text(0, 1.00, "AMAN SEQUENCE (STA Order)", color='cyan', family='monospace', fontsize=9, fontweight='bold')
    ax_seq.text(0, 0.96, "=" * 50, color='cyan', family='monospace', fontsize=8)
    
    ax_seq.text(0, 0.92, f"{'SEQ':<3}|{'CALLSIGN':<9}|{'CAT'}|{'STA(UTC)':<9}|{'ETA(UTC)':<9}|{'STATUS'}", color='cyan',
                family='monospace', fontsize=8)
    ax_seq.text(0, 0.89, "-" * 50, color='cyan', family='monospace', fontsize=8)

    y_pos = 0.85
    for seq_num, f in enumerate(active_f_display[:16]):
        sta_dt = SIM_START_UTC + timedelta(seconds=int(f.assigned_sta_sec))
        eta_dt = SIM_START_UTC + timedelta(seconds=int(sim_time + f.get_ttg_sec()))
        cat_lbl = AC_CATEGORIES[f.category]["label"]

        if f.status == "Conflict":
            line_color = '#ff3333' 
        elif f.status == "Go-Around":
            line_color = '#ff00ff' 
        elif f.status == "Holding":
            line_color = '#ff9900' 
        elif f.status in ["Spd Ctrl", "ILS Lock"]:
            line_color = '#ffff00' 
        else:
            line_color = '#00ffff' 

        line_text = f"{seq_num + 1:<3}|{f.callsign:<9}|{cat_lbl:<3}|{sta_dt.strftime('%H:%M:%S'):<9}|{eta_dt.strftime('%H:%M:%S'):<9}|{f.status}"
        ax_seq.text(0, y_pos, line_text, family='monospace', color=line_color, verticalalignment='top', fontsize=8)
        y_pos -= 0.052

    ax_seq.text(0, 0.02, "[L]=Light ≤200kt  [M]=Medium ≤250kt  [H]=Heavy ≤280kt", color='#888888', family='monospace',
                fontsize=7)

    # --- ARRIVAL LOG WITH SCROLL ----------------------------------
    global log_scroll_offset, auto_scroll
    log_text = "LND HISTORY  (ORIG ETA -> ATA  |  DELAY)\n" + "=" * 52 + "\n"

    max_visible = 14
    if auto_scroll: log_scroll_offset = max(0, len(arrival_history) - max_visible)

    for i, f in enumerate(arrival_history[log_scroll_offset: log_scroll_offset + max_visible]):
        log_text += f"{log_scroll_offset + i + 1:>3}. [{AC_CATEGORIES[f.category]['label']}]{f.callsign:<7} {f.original_eta_str} -> {f.arrival_time_str} | {f.delay_str}\n"

    if not auto_scroll: log_text += "\n[ AUTO-SCROLL OFF - Scroll Down to reactivate ]"
    ax_log.text(0, 1, log_text, family='monospace', color='gray', verticalalignment='top', fontsize=8.5)

ani = FuncAnimation(fig, update, interval=100, cache_frame_data=False)
plt.show()