# =============================================================================
# BENNETT UNIVERSITY CLUB & SOCIETY DISCOVERY PLATFORM
# -----------------------------------------------------------------------------
# A console (text-menu) application that lets students:
#   - browse clubs by category
#   - search clubs by interest/skill keyword
#   - see upcoming events and which clubs are recruiting
#   - register for a club (saved to a CSV file)
#   - track their applications
#   - (organizers) add clubs / update events
#   - view a dashboard with ASCII bar charts
#
# The code is organised into 4 classes:
#   1. Club              - one club and its own small behaviours
#   2. Registration      - one student's application to a club
#   3. DiscoveryPlatform - the "brain": data loading/saving, searching, stats
#   4. PlatformUI        - everything the user sees: menus, input, printing
#
# Data is persisted in two CSV files:
#   clubs_data.csv     -> all clubs
#   registrations.csv  -> all student applications
# =============================================================================
#
# =============================================================================
# EXPERIENTIAL LEARNING (EL) ACTIVITIES 3-7 : WHERE EACH ONE IS IN THIS CODE
# =============================================================================
# Search this file for the tags [EL-3] [EL-4] [EL-5] [EL-6] [EL-7] to jump to
# the exact place where each activity is applied. 
#
# [EL-3] PROBLEM DECOMPOSITION
#    Big problem: students cannot easily discover, compare and join campus
#    clubs, and organizers cannot easily manage recruitment.
#    Sub-problem                  -> Module / main functions
#    1. Store and load data       -> DiscoveryPlatform: load_clubs, save_clubs,
#                                    load_registrations, append_registration
#    2. Find the right club       -> get_clubs_by_category, search_clubs,
#                                    get_open_clubs, Club.matches_interest
#    3. Register a student        -> register_flow, is_duplicate, next_reg_id,
#                                    register_student
#    4. Track applications        -> view_registrations, get_registrations_for
#    5. Organizer management      -> add_club_flow, update_club_flow, add_club,
#                                    update_club
#    6. Analyse the data          -> dashboard + statistics functions
#    7. Safe user input           -> ask_number, ask_text, ask_name,
#                                    ask_enrollment, clean_text
#
# [EL-4] CARD SORTING (organising information, inputs, processes, modules)
#    - Clubs sorted into 5 category 'cards'      -> self.categories
#    - User inputs sorted into 4 types           -> before ask_number
#    - Processes sorted into 8 menu options      -> show_menu / run
#    - Code sorted into 4 classes (data, record, logic, screen)
#    - Alternative approaches compared and justified at each '[EL-4]
#      ALTERNATIVE' comment (search method, sorting, fill rate, storage...).
#
# [EL-5] DECISION TREE DESIGN (nested conditions / control structures)
#    Look for '[EL-5]' tags. Best flowchart candidates:
#    (a) register_flow   (b) ask_number validation   (c) run (main menu)
#    (d) ask_enrollment  (e) interest_matcher        (f) dashboard section [4]
#
# [EL-6] OBJECT MODELING (entities, attributes, methods, relationships)
#    Entities: Club, Registration, DiscoveryPlatform, PlatformUI.
#    Encapsulation : each class keeps its data and the methods that use it.
#    Relationships : Platform HAS-MANY Club and Registration (composition);
#                    PlatformUI HAS-A Platform; Registration refers to a Club
#                    by its name (association).
#    Inheritance   : NOT used in this code (no class extends another). If your
#                    report needs it, present it as a possible future
#                    improvement, not as something implemented.
#
# [EL-7] DATA INTERPRETATION (summary tables, charts, patterns, insights)
#    Statistics functions in DiscoveryPlatform + the dashboard() screen:
#    summary table [1], category chart [2], top-5 chart [3], written
#    insights [4]. Look for the '[EL-7]' tags.
# =============================================================================


# [EL-6] OBJECT MODEL CARD 1 - Club
#    Attributes : club_id, name, category, interest_tags, description,
#                 upcoming_event, recruitment_status, current_members,
#                 max_capacity
#    Methods    : to_csv_row, has_seats, seats_left, is_open, can_accept,
#                 fill_percent, matches_interest
#    Relations  : many Club objects are stored in DiscoveryPlatform.clubs
# -----------------------------------------------------------------------------
# CLASS 1: Club
# Represents a single club/society. Stores its details and provides small
# helper methods (seat checks, search matching, CSV conversion).
# -----------------------------------------------------------------------------
class Club:
    # Constructor: stores all the details of a club as attributes.
    def __init__(self, club_id, name, category, interest_tags, description, upcoming_event, recruitment_status, current_members, max_capacity):
        # [EL-6] ATTRIBUTES of the Club object (the data this entity stores).
        self.club_id = club_id                          # unique id like "CLB-01"
        self.name = name                                # club name
        self.category = category                        # category name (text)
        self.interest_tags = interest_tags              # keywords separated by ";"
        self.description = description                  # short description
        self.upcoming_event = upcoming_event            # next event (text with date/place)
        self.recruitment_status = recruitment_status    # "Open" or "Closed"
        self.current_members = current_members          # how many members joined (int)
        self.max_capacity = max_capacity                # maximum seats (int)

    # Converts the club into one comma-separated line for saving in the CSV file.
    # Numbers must be converted to strings because join() only works on strings.
    def to_csv_row(self):
        parts = [self.club_id, self.name, self.category, self.interest_tags, self.description, self.upcoming_event, self.recruitment_status, str(self.current_members), str(self.max_capacity)]
        return ",".join(parts)

    # [EL-3] DECOMPOSITION: the club behaviours below are small, isolated
    #        functions - each does exactly one job (seat check, status check,
    #        percentage, search match).
    # [EL-6] BEHAVIOURS / ENCAPSULATION: the club answers questions about itself
    #        (has_seats, is_open...), so other classes never repeat this logic.
    # Returns True if there is still at least one free seat.
    def has_seats(self):
        if self.current_members < self.max_capacity:
            return True
        else:
            return False

    # Returns how many seats are still free.
    def seats_left(self):
        return self.max_capacity - self.current_members

    # Returns True if the club's recruitment status is "Open".
    def is_open(self):
        if self.recruitment_status == "Open":
            return True
        else:
            return False

    # [EL-5] DECISION: can_accept = (is_open) AND (has_seats). Four outcomes:
    #        open+seats -> accept | open+full -> reject | closed+seats -> reject
    #        | closed+full -> reject.
    # A club can accept a new member only if recruitment is open AND seats remain.
    def can_accept(self):
        if self.is_open() and self.has_seats():
            return True
        else:
            return False

    # [EL-7] DATA INTERPRETATION: this per-club percentage feeds the dashboard
    #        insights (nearly full >= 85%, needs outreach < 50%).
    # Returns how full the club is, as a percentage (0 to 100).
    # Guards against division by zero if capacity is 0.
    def fill_percent(self):
        # [EL-5] DECISION (guard): if capacity is 0, return 0.0 so the program does
        #        not crash with a division by zero.
        if self.max_capacity == 0:
            return 0.0
        return self.current_members * 100.0 / self.max_capacity

    # Checks whether a search keyword matches this club.
    # Looks (case-insensitively) in name, category, description and tags.
    def matches_interest(self, keyword):
        word = keyword.strip().lower()      # clean the keyword
        # [EL-5] DECISION TREE (search match): empty keyword -> False; otherwise
        #        check name -> category -> description -> tags, return True at the
        #        first match, else False.
        if word == "":                      # empty keyword never matches
            return False
        # [EL-4] ALTERNATIVE APPROACH: (A) substring search in 4 fields (used here)
        #        vs (B) exact tag match only. (A) chosen: simpler for students, finds
        #        partial words ('code' finds 'coding'). Trade-off: may give extra
        #        matches, no spelling-mistake handling.
        if word in self.name.lower():
            return True
        elif word in self.category.lower():
            return True
        elif word in self.description.lower():
            return True
        elif word in self.interest_tags.lower():
            return True
        else:
            return False


# [EL-6] OBJECT MODEL CARD 2 - Registration
#    Attributes : reg_id, student_name, enrollment_no, year_branch,
#                 club_name, skill_note
#    Methods    : to_csv_row
#    Relations  : Platform HAS-MANY Registration objects; each one points to
#                 a Club through club_name (association, not inheritance).
# -----------------------------------------------------------------------------
# CLASS 2: Registration
# Represents one student's application to one club.
# -----------------------------------------------------------------------------
class Registration:
    # Constructor: stores the registration details.
    def __init__(self, reg_id, student_name, enrollment_no, year_branch, club_name, skill_note):
        self.reg_id = reg_id                    # unique id like "REG-101"
        self.student_name = student_name        # applicant's name
        self.enrollment_no = enrollment_no      # e.g. S26CSEU0926
        self.year_branch = year_branch          # e.g. "1st Year CSE"
        # [EL-6] RELATIONSHIP: the link between Registration and Club is stored as
        #        the club's NAME (text), not as a Club object.
        self.club_name = club_name              # name of the club applied to
        self.skill_note = skill_note            # short skill / reason for joining

    # Converts the registration into one CSV line for saving.
    def to_csv_row(self):
        parts = [self.reg_id, self.student_name, self.enrollment_no, self.year_branch, self.club_name, self.skill_note]
        return ",".join(parts)


# [EL-6] OBJECT MODEL CARD 3 - DiscoveryPlatform (manager / logic class)
#    Attributes : club_file, reg_file, headers, categories, clubs,
#                 registrations
#    Methods    : load/save, search, register, add/update club, statistics
# [EL-3] DECOMPOSITION: this class holds the logic sub-problems 1-6 listed in
#        the header map. PlatformUI (below) holds the screen part.
# -----------------------------------------------------------------------------
# CLASS 3: DiscoveryPlatform
# The core logic/data layer. Holds the lists of clubs and registrations,
# reads/writes the CSV files, and provides search and statistics functions.
# It never prints menus; that is the UI class's job.
# -----------------------------------------------------------------------------
class DiscoveryPlatform:
    def __init__(self):
        # File names used for storage
        self.club_file = "clubs_data.csv"
        self.reg_file = "registrations.csv"
        # First line (header) written at the top of each CSV file
        self.club_header = "club_id,name,category,interest_tags,description,upcoming_event,recruitment_status,current_members,max_capacity"
        self.reg_header = "reg_id,student_name,enrollment_no,year_branch,club_name,skill_note"
        # [EL-4] CARD SORTING: every club is sorted into one of these 5 category
        #        'cards'. The default club data below refers to them by index 0-4.
        # The five fixed categories a club can belong to
        self.categories = [
            "Technical & Coding Societies",
            "Cultural / Performing Arts & Music",
            "Media / Literature & Public Speaking",
            "Entrepreneurship / Leadership & Social Impact",
            "Sports & Wellness"
        ]
        # [EL-6] COMPOSITION: the platform OWNS the lists of Club and Registration
        #        objects (one platform -> many clubs, many registrations).
        # In-memory lists that hold the data while the program runs
        self.clubs = []
        self.registrations = []
        # Load existing data from the files when the platform starts
        self.load_clubs()
        self.load_registrations()

    # [EL-3] SUB-PROBLEM 1 - STORE AND LOAD DATA (functions: make_sure_file_exists,
    #        is_number, load_default_clubs, load_clubs, save_clubs,
    #        load_registrations, append_registration).
    # [EL-4] ALTERNATIVE APPROACH: CSV files (used here) vs TXT vs database.
    #        CSV chosen: matches the project instructions, easy to open in Excel,
    #        no extra software. Limitation: a comma inside text breaks a row, so
    #        the UI's clean_text() removes commas.
    # Makes sure a file exists. Opening in "a" (append) mode creates the file
    # if missing, without erasing it if it already exists.
    def make_sure_file_exists(self, filename):
        f = open(filename, "a")
        f.close()

    # [EL-4] ALTERNATIVE APPROACH: own digit-check loop (used here) vs Python's
    #        isdigit(). The loop rejects empty text and accepts only 0-9; it is
    #        also reused on slices of the enrollment number.
    # Returns True only if the text is non-empty and made up entirely of digits.
    # (Custom check, used instead of relying only on str.isdigit.)
    def is_number(self, text):
        if text == "":
            return False
        for ch in text:
            if ch not in "0123456789":
                return False
        return True

    # Fills self.clubs with the built-in 16 starter clubs.
    # Used only when the club CSV file is empty/missing.
    def load_default_clubs(self):
        # [EL-4] CARD SORTING: each row below is one 'club card' (id, name, category
        #        index, tags, description, event, status, members, capacity).
        # [EL-6] These rows are later turned into Club OBJECTS (instantiation).
        # Each row: [id, name, category index, tags, description, event, status, members, capacity]
        # The category index (0-4) points into self.categories.
        data = [
            ["CLB-01", "CSI Bennett Chapter", 0, "coding; software; hackathons; networking", "Computer Society of India chapter running coding contests and tech talks", "CodeSprint Hackathon - 12 Dec at A Block Foyer", "Open", 72, 80],
            ["CLB-02", "IEEE Student Branch", 0, "electronics; robotics; research; hardware", "Hands-on robotics and electronics projects with research mentorship", "RoboWars Prep Workshop - 05 Dec at B Block Electronics Lab", "Open", 48, 70],
            ["CLB-03", "Google Developer Group (GDG) Bennett", 0, "web; cloud; android; ai", "Study jams and build sessions on Google cloud and android and AI tools", "Cloud Study Jam - 08 Dec at N Block Seminar Hall", "Open", 95, 100],
            ["CLB-04", "Mobilon (Mobile App Club)", 0, "apps; uiux; flutter; mobile", "Design and ship mobile apps using Flutter with UI and UX reviews", "Flutter Bootcamp - 10 Dec at A Block Lab 204", "Open", 22, 50],
            ["CLB-05", "Full Stack & Open Source Club", 0, "webdev; git; javascript; python", "Learn full stack web development and contribute to open source projects", "Git and GitHub Workshop - 14 Dec at B Block Lab 101", "Open", 38, 60],
            ["CLB-06", "Ansh (Dramatics & Theatre Society)", 1, "acting; theatre; stage; scriptwriting", "Stage plays and street theatre and script writing circles", "Nukkad Natak Auditions - 06 Dec at Open Air Theatre", "Open", 30, 40],
            ["CLB-07", "Rivaaz (Dance Society)", 1, "dance; choreography; hiphop; classical", "Dance crews for hip hop and western and classical styles", "Dance Crew Showcase - 07 Dec at Main Auditorium", "Closed", 55, 60],
            ["CLB-08", "Pulse (Music Society)", 1, "singing; guitar; band; vocals", "Campus bands and vocal ensembles and jam sessions", "Open Mic Night - 13 Dec at Central Courtyard", "Open", 34, 45],
            ["CLB-09", "Advaita (Fine Arts & Craft Society)", 1, "painting; sketching; design; art", "Painting and sketching and craft workshops for all skill levels", "Canvas and Clay Workshop - 11 Dec at C Block Art Studio", "Open", 15, 40],
            ["CLB-10", "Cerebrum (Literary & Debating Society)", 2, "debate; mun; writing; speaking", "Debates and model united nations and creative writing meetups", "Bennett MUN Orientation - 09 Dec at Moot Court Hall", "Open", 42, 60],
            ["CLB-11", "ISAC (Photography & Film Club)", 2, "photography; filmmaking; editing; camera", "Photo walks and short film making and video editing sessions", "Campus Photowalk - 15 Dec at Main Gate", "Closed", 36, 40],
            ["CLB-12", "The Bennett Chronicle (Campus Media)", 2, "journalism; anchoring; content; podcast", "Student run campus news and anchoring and podcast team", "Podcast Pilot Recording - 16 Dec at Media Lab", "Open", 12, 35],
            ["CLB-13", "Bennett Hatchery & E-Cell", 3, "startup; business; pitching; entrepreneurship", "Startup ideation and pitching and founder mentorship", "Startup Pitch Day - 18 Dec at Hatchery Incubation Centre", "Open", 58, 75],
            ["CLB-14", "Enactus Bennett", 3, "social; volunteering; leadership; sustainability", "Social entrepreneurship projects for community and sustainability", "Village Outreach Drive - 20 Dec at Dadri Village", "Open", 20, 50],
            ["CLB-15", "BU Sports Committee", 4, "football; cricket; basketball; badminton; athletics", "Inter hostel tournaments and university team trials", "Inter Hostel Football Cup - 04 Dec at Main Sports Ground", "Open", 110, 150],
            ["CLB-16", "Yoga & Wellness Club", 4, "fitness; yoga; mindfulness; health", "Morning yoga and mindfulness and fitness challenges", "Sunrise Yoga Session - 03 Dec at Sports Complex Lawn", "Open", 18, 40]
        ]
        self.clubs = []
        # Convert each row into a Club object (swap the category index for its name)
        for row in data:
            club = Club(row[0], row[1], self.categories[row[2]], row[3], row[4], row[5], row[6], row[7], row[8])
            self.clubs.append(club)

    # Reads clubs from clubs_data.csv into self.clubs.
    # Skips blank lines, the header line, and any malformed lines.
    # If nothing valid was loaded, falls back to the default clubs and saves them.
    def load_clubs(self):
        self.make_sure_file_exists(self.club_file)
        f = open(self.club_file, "r")
        lines = f.readlines()
        f.close()
        self.clubs = []
        for line in lines:
            line = line.strip()
            if line == "":
                continue                    # ignore empty lines
            parts = line.split(",")
            # [EL-5] DECISION TREE (row filtering): blank line -> skip; not 9 fields ->
            #        skip; header row -> skip; members/capacity not numbers -> skip;
            #        otherwise create a Club. After the loop: no valid club -> load
            #        defaults.
            if len(parts) != 9:
                continue                    # a valid club row has exactly 9 fields
            if parts[0] == "club_id":
                continue                    # skip the header row
            # Only accept the row if members and capacity are proper numbers
            if self.is_number(parts[7]) and self.is_number(parts[8]):
                club = Club(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6], int(parts[7]), int(parts[8]))
                self.clubs.append(club)
        # No valid clubs found -> use defaults and write them to the file
        if len(self.clubs) == 0:
            self.load_default_clubs()
            self.save_clubs()

    # Writes all clubs to clubs_data.csv (overwrites the file with "w" mode).
    def save_clubs(self):
        f = open(self.club_file, "w")
        f.write(self.club_header + "\n")    # header first
        for club in self.clubs:
            f.write(club.to_csv_row() + "\n")
        f.close()

    # Reads registrations from registrations.csv into self.registrations.
    # If the file has no content at all, writes just the header line.
    def load_registrations(self):
        self.make_sure_file_exists(self.reg_file)
        f = open(self.reg_file, "r")
        lines = f.readlines()
        f.close()
        self.registrations = []
        has_content = False                 # tracks whether the file had any non-blank line
        for line in lines:
            line = line.strip()
            if line == "":
                continue
            has_content = True
            parts = line.split(",")
            if len(parts) != 6:
                continue                    # a valid registration row has 6 fields
            if parts[0] == "reg_id":
                continue                    # skip the header row
            reg = Registration(parts[0], parts[1], parts[2], parts[3], parts[4], parts[5])
            self.registrations.append(reg)
        # Brand-new/empty file -> write the header so later appends line up
        if has_content == False:
            f = open(self.reg_file, "w")
            f.write(self.reg_header + "\n")
            f.close()

    # Adds ONE registration to the end of the file ("a" = append, nothing erased).
    def append_registration(self, reg):
        f = open(self.reg_file, "a")
        f.write(reg.to_csv_row() + "\n")
        f.close()

    # [EL-3] SUB-PROBLEM 2 - FIND THE RIGHT CLUB (functions: get_clubs_by_category,
    #        search_clubs, get_open_clubs, Club.matches_interest).
    # Returns a list of all clubs belonging to the given category name.
    def get_clubs_by_category(self, category):
        result = []
        for club in self.clubs:
            if club.category == category:
                result.append(club)
        return result

    # Returns clubs matching the keyword.
    # If open_only is True, only clubs with "Open" recruitment are included.
    def search_clubs(self, keyword, open_only):
        result = []
        for club in self.clubs:
            if club.matches_interest(keyword):
                # [EL-5] NESTED DECISION: if keyword matches -> if open_only is True -> keep
                #        only open clubs; otherwise keep every matching club.
                if open_only == True:
                    if club.is_open():
                        result.append(club)
                else:
                    result.append(club)
        return result

    # [EL-4] ALTERNATIVE APPROACH: search_clubs(open_only) checks only the status
    #        (is_open), but get_open_clubs uses can_accept (status AND free
    #        seats). Two separate functions were kept because registration must
    #        never show a full club, while searching may.
    # Returns clubs that can currently accept applicants (open AND have seats).
    def get_open_clubs(self):
        result = []
        for club in self.clubs:
            if club.can_accept():
                result.append(club)
        return result

    # Checks whether a club with this name already exists (case-insensitive).
    def club_name_exists(self, name):
        for club in self.clubs:
            if club.name.lower() == name.lower():
                return True
        return False

    # [EL-3] SUB-PROBLEM 3 - REGISTER A STUDENT (functions: is_duplicate,
    #        next_reg_id, register_student; screen: register_flow).
    # [EL-5] DECISION: duplicate = same enrollment number AND same club name.
    # Checks if the same student (enrollment no.) already applied to the same club.
    def is_duplicate(self, enrollment_no, club_name):
        for reg in self.registrations:
            if reg.enrollment_no == enrollment_no and reg.club_name == club_name:
                return True
        return False

    # Generates the next registration id, e.g. "REG-101", "REG-102", ...
    # Starts counting from 100 and finds the biggest number already used.
    def next_reg_id(self):
        biggest = 100
        for reg in self.registrations:
            parts = reg.reg_id.split("-")           # "REG-105" -> ["REG", "105"]
            if len(parts) == 2 and self.is_number(parts[1]):
                number = int(parts[1])
                if number > biggest:
                    biggest = number
        return "REG-" + str(biggest + 1)

    # Generates the next club id, e.g. "CLB-17". Numbers below 10 get a leading 0.
    def next_club_id(self):
        biggest = 0
        for club in self.clubs:
            parts = club.club_id.split("-")
            if len(parts) == 2 and self.is_number(parts[1]):
                number = int(parts[1])
                if number > biggest:
                    biggest = number
        new_number = biggest + 1
        # [EL-5] DECISION: ids below 10 get a leading zero (CLB-09), others do not
        #        (CLB-17).
        if new_number < 10:
            return "CLB-0" + str(new_number)
        else:
            return "CLB-" + str(new_number)

    # Registers a student in a club:
    #   1) creates the Registration object  2) stores it in memory and the file
    #   3) increases the club's member count  4) saves the clubs file
    def register_student(self, student_name, enrollment_no, year_branch, club, skill_note):
        reg_id = self.next_reg_id()
        # [EL-6] INSTANTIATION: a new Registration object is created here, then
        #        stored in the platform's list (composition).
        reg = Registration(reg_id, student_name, enrollment_no, year_branch, club.name, skill_note)
        self.registrations.append(reg)
        self.append_registration(reg)
        club.current_members = club.current_members + 1
        self.save_clubs()
        return reg

    # Returns all registrations made with the given enrollment number.
    def get_registrations_for(self, enrollment_no):
        result = []
        for reg in self.registrations:
            if reg.enrollment_no == enrollment_no:
                result.append(reg)
        return result

    # [EL-3] SUB-PROBLEM 5 - ORGANIZER MANAGEMENT (functions: add_club,
    #        update_club; screens: add_club_flow, update_club_flow).
    # Creates a new club with an auto-generated id, stores it and saves the file.
    def add_club(self, name, category, tags, description, event, status, members, capacity):
        club_id = self.next_club_id()
        # [EL-6] INSTANTIATION: a new Club object is created from organizer input.
        club = Club(club_id, name, category, tags, description, event, status, members, capacity)
        self.clubs.append(club)
        self.save_clubs()
        return club

    # Updates a club's event and/or status. An empty string means "keep as is".
    def update_club(self, club, new_event, new_status):
        # [EL-5] DECISION: empty text means 'keep the old value', so the organizer
        #        can change only the event, only the status, or both.
        if new_event != "":
            club.upcoming_event = new_event
        if new_status != "":
            club.recruitment_status = new_status
        self.save_clubs()

    # [EL-3] SUB-PROBLEM 6 - ANALYSE THE DATA (all statistics functions below
    #        feed the dashboard screen).
    # [EL-7] DATA INTERPRETATION: raw club data -> numbers -> charts -> insights.
    # ------------------------- Statistics helpers -------------------------

    # [EL-7] SUMMARY TABLE (dashboard section 1): total_members, total_capacity,
    #        fill_rate and count_open give the headline numbers.
    # Total number of members across all clubs.
    def total_members(self):
        total = 0
        for club in self.clubs:
            total = total + club.current_members
        return total

    # Total seats (capacity) across all clubs.
    def total_capacity(self):
        total = 0
        for club in self.clubs:
            total = total + club.max_capacity
        return total

    # [EL-4] ALTERNATIVE APPROACH: (A) total members / total capacity (used here)
    #        vs (B) average of each club's percentage. (A) chosen because a big
    #        club counts more than a small one, which reflects real seat usage.
    # [EL-7] This one number decides the final 'healthy / moderate' verdict.
    # Overall fill percentage of the whole campus (members / capacity * 100).
    def fill_rate(self):
        capacity = self.total_capacity()
        if capacity == 0:
            return 0.0
        return self.total_members() * 100.0 / capacity

    # Counts how many clubs have "Open" recruitment.
    def count_open(self):
        count = 0
        for club in self.clubs:
            if club.is_open():
                count = count + 1
        return count

    # [EL-7] CHART DATA (dashboard section 2): clubs per category. Pattern to
    #        read: which category has the most / fewest clubs.
    # Returns a list of [category name, number of clubs in it] for every category.
    def category_counts(self):
        result = []
        for category in self.categories:
            count = 0
            for club in self.clubs:
                if club.category == category:
                    count = count + 1
            result.append([category, count])
        return result

    # [EL-7] RANKING (dashboard section 3): top N clubs by member count.
    # Returns the top N clubs sorted by member count (highest first).
    # Works on a copy so the original self.clubs order is not disturbed.
    def top_clubs(self, how_many):
        # [EL-4] ALTERNATIVE APPROACH: hand-written swap sort (used here, O(n^2),
        #        fine for 16 clubs, shows the logic) vs Python's sorted() (shorter
        #        and faster for large data). Sorting a COPY keeps self.clubs order.
        copy_list = []
        for club in self.clubs:
            copy_list.append(club)
        # Simple selection-style sort done by hand: swap whenever a later club
        # has more members than the one at position i.
        i = 0
        while i < len(copy_list):
            j = i + 1
            while j < len(copy_list):
                if copy_list[j].current_members > copy_list[i].current_members:
                    temp = copy_list[i]
                    copy_list[i] = copy_list[j]
                    copy_list[j] = temp
                j = j + 1
            i = i + 1
        # Keep only the first "how_many" clubs
        result = []
        for club in copy_list:
            if len(result) < how_many:
                result.append(club)
        return result

    # [EL-7] PATTERN IDENTIFICATION: finds the biggest category, and handles a
    #        tie by returning every category with the same highest count.
    # Finds the category (or categories, if tied) with the most clubs.
    # Returns [list of category names, the highest club count].
    def largest_categories(self):
        counts = self.category_counts()
        biggest = 0
        for item in counts:
            if item[1] > biggest:
                biggest = item[1]
        names = []
        for item in counts:
            if item[1] == biggest and biggest > 0:
                names.append(item[0])
        return [names, biggest]

    # [EL-7] INSIGHT RULE: club >= 85% full -> 'apply quickly' (demand pattern).
    # Clubs that are 85% full or more (about to run out of seats).
    def nearly_full_clubs(self):
        result = []
        for club in self.clubs:
            if club.fill_percent() >= 85:
                result.append(club)
        return result

    # [EL-7] INSIGHT RULE: club < 50% full -> 'needs more outreach'.
    # Clubs that are under 50% full (need more outreach).
    def low_fill_clubs(self):
        result = []
        for club in self.clubs:
            if club.fill_percent() < 50:
                result.append(club)
        return result


# [EL-6] OBJECT MODEL CARD 4 - PlatformUI (screen / interface class)
#    Attributes : platform, bar_char, line
#    Methods    : input helpers, menu, one screen function per menu option
#    Relations  : PlatformUI HAS-A DiscoveryPlatform (it calls it for data).
# [EL-4] ARCHITECTURE DECISION (card sorting of code): logic and screen are
#        kept in separate classes, so a website/app could reuse the same
#        DiscoveryPlatform later with a different interface.
# -----------------------------------------------------------------------------
# CLASS 4: PlatformUI
# The user interface layer. Handles menus, validated input and printing.
# It talks to DiscoveryPlatform for all data and logic.
# -----------------------------------------------------------------------------
class PlatformUI:
    def __init__(self, platform):
        # [EL-6] RELATIONSHIP: the UI keeps a reference to the platform object and
        #        uses it for all data work (association / has-a).
        self.platform = platform            # the data/logic object this UI uses
        self.bar_char = chr(35)             # chr(35) is the "#" character, used for ASCII bars
        self.line = "=" * 64                # a 64-character separator line

    # [EL-3] SUB-PROBLEM 7 - SAFE USER INPUT (ask_number, clean_text, ask_text,
    #        ask_name, ask_enrollment, pause).
    # [EL-4] CARD SORTING OF USER INPUTS - every input is sorted into one type:
    #        1) menu / number choice -> ask_number (range checked)
    #        2) free text            -> ask_text (length checked)
    #        3) person name          -> ask_name (letters only)
    #        4) enrollment number    -> ask_enrollment (format checked)
    # Keeps asking until the user types a valid whole number between low and high.
    # Handles blank input, non-digits, very long numbers and out-of-range values.
    def ask_number(self, message, low, high):
        while True:
            text = input(message).strip()
            # [EL-5] DECISION TREE (ask_number): blank? -> error | not digits? -> error |
            #        more than 6 digits? -> error | out of range? -> error | else return
            #        the number. The while-loop repeats until the input is valid.
            if text == "":
                print("  Error: Input cannot be blank. Please enter a number.")
            elif not text.isdigit() or not self.platform.is_number(text):
                print("  Error: Please type digits only (no letters/symbols/spaces).")
            elif len(text) > 6:
                print("  Error: That number is too long. Enter between " + str(low) + " and " + str(high) + ".")
            else:
                number = int(text)
                if number < low or number > high:
                    print("  Error: Out of range. Enter a number between " + str(low) + " and " + str(high) + ".")
                else:
                    return number

    # Cleans text so it is safe to store in a CSV file:
    # replaces commas and tabs with spaces (commas would break the CSV columns),
    # collapses repeated spaces into one, and trims the ends.
    def clean_text(self, text):
        text = text.replace(",", " ")
        text = text.replace("\t", " ")
        while "  " in text:
            text = text.replace("  ", " ")
        return text.strip()

    # Asks for free text and keeps asking until its length is within min_len..max_len.
    def ask_text(self, message, min_len, max_len):
        while True:
            text = self.clean_text(input(message))
            if text == "":
                print("  Error: This field cannot be blank.")
            elif len(text) < min_len:
                print("  Error: Too short. Please type at least " + str(min_len) + " characters.")
            elif len(text) > max_len:
                print("  Error: Too long. Please keep it under " + str(max_len) + " characters.")
            else:
                return text

    # Asks for a person's name. Only letters, spaces and "." are allowed,
    # length 2-40. The name is returned in Title Case.
    def ask_name(self, message):
        while True:
            text = self.clean_text(input(message))
            valid = True
            # [EL-5] DECISION (ask_name): length 2-40 AND only letters/space/dot,
            #        otherwise show an error and ask again.
            if len(text) < 2 or len(text) > 40:
                valid = False
            for ch in text:
                if not ch.isalpha() and ch != " " and ch != ".":
                    valid = False
            if valid:
                return text.title()
            else:
                print("  Error: Name must be 2-40 characters with letters and spaces only.")

    # Asks for a Bennett enrollment number and validates its format:
    #  - 10 to 15 characters, letters/digits only
    #  - must start with "S"
    #  - characters 2-3 (index 1 and 2) must be digits (the admission year)
    #  - the last 4 characters must be digits
    # Example valid value: S26CSEU0926
    def ask_enrollment(self, message):
        while True:
            text = input(message).strip().upper()
            # [EL-5] DECISION TREE (ask_enrollment): length 10-15? -> letters/digits only?
            #        -> starts with 'S'? -> chars 2-3 digits? -> last 4 digits? Any 'no'
            #        makes it invalid; all 'yes' returns the enrollment number.
            valid = True
            if len(text) < 10 or len(text) > 15:
                valid = False
            elif not text.isalnum():
                valid = False
            elif text[0] != "S":
                valid = False
            elif not self.platform.is_number(text[1:3]):
                valid = False
            elif not self.platform.is_number(text[len(text) - 4:]):
                valid = False
            if valid:
                return text
            else:
                print("  Error: Invalid enrollment number. Example format: S26CSEU0926")

    # Waits for the user to press Enter before going back to the main menu.
    def pause(self):
        input("\nPress Enter to return to the main menu...")

    # Prints one club as a neat boxed "card".
    def show_card(self, club):
        print("+" + "-" * 62 + "+")
        print("| [" + club.club_id + "] " + club.name)
        print("| Category : " + club.category)
        print("| Tags     : " + club.interest_tags)
        print("| About    : " + club.description)
        print("| Event    : " + club.upcoming_event)
        # Build the seats text, e.g. "72 / 80 filled (8 seats left)" or "... (FULL)"
        seats_text = str(club.current_members) + " / " + str(club.max_capacity) + " filled"
        # [EL-5] DECISION: seats left -> show '(N seats left)', otherwise '(FULL)'.
        if club.has_seats():
            seats_text = seats_text + " (" + str(club.seats_left()) + " seats left)"
        else:
            seats_text = seats_text + " (FULL)"
        print("| Seats    : " + seats_text)
        print("| Status   : " + club.recruitment_status)
        print("+" + "-" * 62 + "+")

    # [EL-4] CARD SORTING OF PROCESSES: the 8 menu options are the process
    #        cards - browse, search, events, register, track, organizer,
    #        dashboard, exit.
    # [EL-3] Each option is handled by its own screen function (see run).
    # Prints the main menu.
    def show_menu(self):
        print("\n" + self.line)
        print("   BENNETT UNIVERSITY CLUB & SOCIETY DISCOVERY PLATFORM")
        print(self.line)
        print("  1. Browse Clubs by Category")
        print("  2. Smart Interest & Skill Matcher")
        print("  3. Upcoming Events & Recruitment Board")
        print("  4. Apply / Register for a Club")
        print("  5. View My Registrations / Application Tracker")
        print("  6. Organizer Mode (Add Club / Update Event)")
        print("  7. Data Dashboard & ASCII Charts")
        print("  8. Save & Exit")
        print(self.line)

    # Main program loop: shows the menu, reads a choice and calls the matching
    # feature. Repeats until the user chooses 8 (Save & Exit).
    def run(self):
        print("\nWelcome! Loaded " + str(len(self.platform.clubs)) + " clubs and " + str(len(self.platform.registrations)) + " registrations.")
        while True:
            self.show_menu()
            choice = self.ask_number("Enter your choice (1-8): ", 1, 8)
            # [EL-5] DECISION TREE (main menu): choice 1..7 -> call that feature;
            #        choice 8 -> save and exit. The infinite loop only ends with 'break'.
            if choice == 1:
                self.browse_by_category()
            elif choice == 2:
                self.interest_matcher()
            elif choice == 3:
                self.events_board()
            elif choice == 4:
                self.register_flow()
            elif choice == 5:
                self.view_registrations()
            elif choice == 6:
                self.organizer_mode()
            elif choice == 7:
                self.dashboard()
            else:
                # Choice 8: save the clubs file, say goodbye and leave the loop
                self.platform.save_clubs()
                print("\nAll data saved to clubs_data.csv and registrations.csv.")
                print("Thank you for using the Bennett Club Discovery Platform. Goodbye!")
                break

    # [EL-3] MENU OPTION 1 = sub-problem 2 (find the right club by category).
    # MENU OPTION 1: lists the categories and shows the clubs of the chosen one
    # (or all clubs if option 6 is picked).
    def browse_by_category(self):
        print("\n--- BROWSE CLUBS BY CATEGORY ---")
        number = 1
        for category in self.platform.categories:
            print("  " + str(number) + ". " + category)
            number = number + 1
        print("  6. View All Clubs")
        choice = self.ask_number("Select a category (1-6): ", 1, 6)
        # [EL-5] DECISION: 6 -> show all clubs; 1-5 -> show only that category.
        if choice == 6:
            selected = self.platform.clubs
            title = "All Clubs"
        else:
            title = self.platform.categories[choice - 1]    # menu is 1-based, list is 0-based
            selected = self.platform.get_clubs_by_category(title)
        print("\nShowing: " + title + " (" + str(len(selected)) + " clubs)")
        if len(selected) == 0:
            print("No clubs found in this category yet.")
        else:
            for club in selected:
                self.show_card(club)
        self.pause()

    # MENU OPTION 2: searches clubs by a keyword (interest/skill), optionally
    # only those with open recruitment, and shows matching cards.
    def interest_matcher(self):
        print("\n--- SMART INTEREST & SKILL MATCHER ---")
        print("Examples: coding, dance, startup, photography, football, debate")
        keyword = self.ask_text("Enter an interest or skill keyword: ", 2, 30).lower()
        print("  1. Open Recruitment Only")
        print("  2. Show All Clubs")
        filter_choice = self.ask_number("Choose filter (1-2): ", 1, 2)
        # [EL-5] DECISION: filter 1 -> search only open clubs; filter 2 -> search all.
        if filter_choice == 1:
            results = self.platform.search_clubs(keyword, True)
        else:
            results = self.platform.search_clubs(keyword, False)
        if len(results) == 0:
            # [EL-5] NESTED DECISION (no results): if the open-only filter was used AND
            #        clubs exist without the filter -> 'none are recruiting'; else ->
            #        'no club matched'. Gives the user a useful hint.
            # Give a helpful hint if clubs exist but none are recruiting
            if filter_choice == 1 and len(self.platform.search_clubs(keyword, False)) > 0:
                print("\nClubs match '" + keyword + "' but none are recruiting right now. Try filter 2.")
            else:
                print("\nNo clubs matched '" + keyword + "'. Try a broader word like 'tech' or 'music'.")
        else:
            print("\nFound " + str(len(results)) + " matching club(s) for '" + keyword + "':")
            for club in results:
                self.show_card(club)
        self.pause()

    # MENU OPTION 3: shows every club's upcoming event, split into clubs that
    # are recruiting (open) and clubs that are not (closed).
    def events_board(self):
        print("\n--- UPCOMING EVENTS & RECRUITMENT BOARD ---")
        print("\n>>> OPEN RECRUITMENT DRIVES (Apply now!) <<<")
        # [EL-4] CARD SORTING: every club is sorted into one of two groups - OPEN
        #        (recruiting) or CLOSED. Inside the open group: free seats -> show
        #        seats left, no seats -> 'FULL'.
        open_count = 0
        for club in self.platform.clubs:
            if club.is_open():
                open_count = open_count + 1
                seats = str(club.seats_left()) + " seats left"
                if not club.has_seats():
                    seats = "FULL"
                print("  [OPEN] " + club.name)
                print("         Event: " + club.upcoming_event + " | " + seats)
        if open_count == 0:
            print("  No clubs are recruiting right now.")
        print("\n>>> OTHER EVENTS (Recruitment Closed) <<<")
        closed_count = 0
        for club in self.platform.clubs:
            if not club.is_open():
                closed_count = closed_count + 1
                print("  [CLOSED] " + club.name)
                print("           Event: " + club.upcoming_event)
        if closed_count == 0:
            print("  None. Every club is recruiting!")
        print("\nTotal events listed: " + str(len(self.platform.clubs)))
        self.pause()

    # [EL-3] MENU OPTION 4 = sub-problem 3 (register a student).
    # MENU OPTION 4: the full registration process.
    # Steps: pick a club -> enter details -> duplicate check -> re-check
    # availability -> save -> print receipt.
    def register_flow(self):
        print("\n--- APPLY / REGISTER FOR A CLUB ---")
        open_clubs = self.platform.get_open_clubs()
        # [EL-5] DECISION TREE (register_flow) - good flowchart candidate:
        #    Any club open with seats? -- No --> message, return to menu
        #       | Yes
        #    Pick a club (0 = cancel)? -- 0 --> cancelled
        #       | club chosen
        #    Enter name, enrollment (validated)
        #    Duplicate (same student + same club)? -- Yes --> blocked
        #       | No
        #    Enter branch and skill note
        #    Club still open and not full? -- No --> 'just became full/closed'
        #       | Yes
        #    Save registration, update member count, print receipt
        # Nothing to register for
        if len(open_clubs) == 0:
            print("Sorry, no clubs have open recruitment with free seats right now.")
            self.pause()
            return
        print("Clubs with OPEN recruitment and free seats:")
        number = 1
        for club in open_clubs:
            print("  " + str(number) + ". " + club.name + " (" + str(club.seats_left()) + " seats left)")
            number = number + 1
        print("  0. Cancel")
        choice = self.ask_number("Select a club (0-" + str(len(open_clubs)) + "): ", 0, len(open_clubs))
        # [EL-5] DECISION: 0 = user cancelled the registration.
        if choice == 0:
            print("Registration cancelled.")
            self.pause()
            return
        club = open_clubs[choice - 1]
        # Collect and validate the student's details
        student_name = self.ask_name("Student Name: ")
        enrollment_no = self.ask_enrollment("Bennett Enrollment No. (e.g. S26CSEU0926): ")
        # [EL-5] DECISION: duplicate application -> stop; otherwise continue.
        # Block the same student from applying to the same club twice
        if self.platform.is_duplicate(enrollment_no, club.name):
            print("\nYou have already applied to " + club.name + " with " + enrollment_no + ".")
            print("Duplicate registration blocked.")
            self.pause()
            return
        year_branch = self.ask_text("Batch / Branch (e.g. 1st Year CSE): ", 3, 40)
        skill_note = self.ask_text("Short skill / reason for joining: ", 5, 120)
        # [EL-5] DECISION (safety re-check): the club may have filled up or closed
        #        while the user was typing, so it is checked once more before saving.
        # Final safety check: the club may have filled up / closed meanwhile
        if not club.can_accept():
            print("\nSorry, this club just became full or closed.")
            self.pause()
            return
        # Save the registration and print a receipt
        reg = self.platform.register_student(student_name, enrollment_no, year_branch, club, skill_note)
        print("\n" + self.line)
        print("            REGISTRATION RECEIPT")
        print(self.line)
        print("  Registration ID : " + reg.reg_id)
        print("  Student Name    : " + reg.student_name)
        print("  Enrollment No.  : " + reg.enrollment_no)
        print("  Batch / Branch  : " + reg.year_branch)
        print("  Club            : " + reg.club_name)
        print("  Skill / Reason  : " + reg.skill_note)
        print("  Club Members    : " + str(club.current_members) + " / " + str(club.max_capacity))
        print(self.line)
        print("  Saved to registrations.csv. Good luck at " + club.upcoming_event + "!")
        self.pause()

    # Helper: prints a list of registrations in a simple table-like layout.
    def print_registration_table(self, regs):
        print("-" * 64)
        for reg in regs:
            print("  " + reg.reg_id + " | " + reg.club_name)
            print("           " + reg.student_name + " (" + reg.enrollment_no + ") - " + reg.year_branch)
            print("           Note: " + reg.skill_note)
            print("-" * 64)

    # [EL-3] MENU OPTION 5 = sub-problem 4 (track applications).
    # MENU OPTION 5: application tracker. Lets the user search registrations by
    # enrollment number, or view all of them.
    def view_registrations(self):
        print("\n--- APPLICATION TRACKER ---")
        self.platform.load_registrations()      # reload from file to get the latest data
        print("  1. Search by my Enrollment Number")
        print("  2. Show all registrations")
        choice = self.ask_number("Choose (1-2): ", 1, 2)
        # [EL-5] DECISION: 1 -> search by enrollment (found? show : 'not found');
        #        2 -> show all (any? show : 'none yet').
        if choice == 1:
            enrollment_no = self.ask_enrollment("Enter Enrollment No.: ")
            regs = self.platform.get_registrations_for(enrollment_no)
            if len(regs) == 0:
                print("\nNo applications found for " + enrollment_no + ".")
            else:
                print("\n" + enrollment_no + " has applied to " + str(len(regs)) + " club(s):")
                self.print_registration_table(regs)
        else:
            regs = self.platform.registrations
            if len(regs) == 0:
                print("\nNo registrations have been made yet.")
            else:
                print("\nAll registrations (" + str(len(regs)) + "):")
                self.print_registration_table(regs)
        self.pause()

    # [EL-3] MENU OPTION 6 = sub-problem 5 (organizer management).
    # MENU OPTION 6: sub-menu for organizers (add a club / update a club).
    def organizer_mode(self):
        print("\n--- ORGANIZER MODE ---")
        print("  1. Add a New Club")
        print("  2. Update a Club's Event / Recruitment Status")
        print("  3. Back to Main Menu")
        choice = self.ask_number("Choose (1-3): ", 1, 3)
        # [EL-5] DECISION: 1 -> add club; 2 -> update club; 3 -> back to main menu.
        if choice == 1:
            self.add_club_flow()
        elif choice == 2:
            self.update_club_flow()
        else:
            return                              # option 3: go back without pausing
        self.pause()

    # Asks for a recruitment status and returns "Open", "Closed", or "" (keep
    # current). The "keep current" option only appears when allow_keep is True.
    def ask_status(self, allow_keep):
        print("  1. Open")
        print("  2. Closed")
        # [EL-5] DECISION: show the extra 'Keep current status' option only when
        #        updating (not when adding a new club).
        if allow_keep:
            print("  3. Keep current status")
            choice = self.ask_number("Recruitment status (1-3): ", 1, 3)
        else:
            choice = self.ask_number("Recruitment status (1-2): ", 1, 2)
        if choice == 1:
            return "Open"
        elif choice == 2:
            return "Closed"
        else:
            return ""                           # empty string = keep the old status

    # Organizer feature: collects all details and adds a brand-new club.
    def add_club_flow(self):
        print("\n--- ADD A NEW CLUB ---")
        # Keep asking until the name is not already used by another club
        while True:
            name = self.ask_text("Club Name: ", 3, 50)
            # [EL-5] DECISION: name already used -> error and ask again; new name ->
            #        leave the loop with break.
            if self.platform.club_name_exists(name):
                print("  Error: A club with this name already exists.")
            else:
                break
        # Show the category list and let the organizer pick one
        number = 1
        for category in self.platform.categories:
            print("  " + str(number) + ". " + category)
            number = number + 1
        cat_choice = self.ask_number("Pick a category (1-5): ", 1, 5)
        category = self.platform.categories[cat_choice - 1]
        # Tags: accept spaces or ";" as separators, then store them as "a; b; c"
        raw_tags = self.ask_text("Interest tags (separate with spaces or ;): ", 2, 80).lower()
        raw_tags = raw_tags.replace(";", " ")
        words = raw_tags.split()
        tags = "; ".join(words)
        description = self.ask_text("Short description: ", 5, 100)
        event = self.ask_text("Upcoming event (e.g. Intro Meet - 10 Dec at A Block): ", 5, 80)
        status = self.ask_status(False)
        capacity = self.ask_number("Maximum capacity (1-500): ", 1, 500)
        # Current members can't be more than the capacity just entered
        members = self.ask_number("Current members (0-" + str(capacity) + "): ", 0, capacity)
        club = self.platform.add_club(name, category, tags, description, event, status, members, capacity)
        print("\nNew club added and saved to clubs_data.csv:")
        self.show_card(club)

    # Organizer feature: choose a club, then optionally change its event and/or
    # recruitment status.
    def update_club_flow(self):
        print("\n--- UPDATE CLUB EVENT / STATUS ---")
        # List all clubs with their current recruitment status
        number = 1
        for club in self.platform.clubs:
            print("  " + str(number) + ". [" + club.club_id + "] " + club.name + " - " + club.recruitment_status)
            number = number + 1
        choice = self.ask_number("Select a club (1-" + str(len(self.platform.clubs)) + "): ", 1, len(self.platform.clubs))
        club = self.platform.clubs[choice - 1]
        print("Current event: " + club.upcoming_event)
        print("  1. Enter a new event")
        print("  2. Keep current event")
        event_choice = self.ask_number("Choose (1-2): ", 1, 2)
        new_event = ""                          # empty = keep the old event
        # [EL-5] DECISION: 1 -> ask for a new event; 2 -> keep the current event.
        if event_choice == 1:
            new_event = self.ask_text("New upcoming event: ", 5, 80)
        print("Current status: " + club.recruitment_status)
        new_status = self.ask_status(True)
        self.platform.update_club(club, new_event, new_status)
        print("\nClub updated and saved to clubs_data.csv:")
        self.show_card(club)

    # [EL-7] CHART HELPER: pad() lines up the labels so the charts look like a
    #        neat table.
    # Pads text with spaces on the right until it is "width" characters long
    # (used to line up columns in the dashboard).
    def pad(self, text, width):
        while len(text) < width:
            text = text + " "
        return text

    # [EL-7] CHART HELPER: turns a number into a bar of '#' characters, scaled so
    #        the biggest value fills max_width (a text-based bar chart).
    # Builds an ASCII bar of "#" characters whose length is proportional to
    # value compared to the biggest value (scaled to max_width characters).
    # Any non-zero value gets at least 1 character so it stays visible.
    def make_bar(self, value, biggest, max_width):
        if biggest == 0:
            return ""
        length = value * max_width // biggest
        if value > 0 and length == 0:
            length = 1
        return self.bar_char * length

    # [EL-3] MENU OPTION 7 = sub-problem 6 (analyse the data).
    # [EL-7] DATA INTERPRETATION CHALLENGE - the 4 sections below:
    #    [1] summary table   [2] category bar chart   [3] top-5 bar chart
    #    [4] plain-English insights (patterns + recommendations)
    # MENU OPTION 7: statistics dashboard with ASCII charts and a plain-English
    # interpretation of the data.
    def dashboard(self):
        platform = self.platform
        print("\n" + self.line)
        print("        DATA INTERPRETATION & VISUALIZATION DASHBOARD")
        print(self.line)
        # Gather the headline numbers
        total_clubs = len(platform.clubs)
        total_members = platform.total_members()
        total_capacity = platform.total_capacity()
        open_count = platform.count_open()
        closed_count = total_clubs - open_count
        # [EL-7] SUMMARY TABLE: totals, fill rate, open vs closed, applications.
        # Section 1: overall numbers
        print("\n[1] CAMPUS SUMMARY")
        print("  Total Clubs                : " + str(total_clubs))
        print("  Total Registered Seats     : " + str(total_members) + " out of " + str(total_capacity))
        print("  Overall Campus Fill Rate   : " + str(round(platform.fill_rate(), 1)) + "%")
        print("  Open vs Closed Recruitment : " + str(open_count) + " Open : " + str(closed_count) + " Closed")
        print("  Applications via Platform  : " + str(len(platform.registrations)))

        # [EL-7] PERFORMANCE CHART 1: clubs per category (pattern: category size).
        # Section 2: bar chart of number of clubs in each category
        print("\n[2] CLUBS PER CATEGORY")
        counts = platform.category_counts()
        biggest = 0         # largest count (used to scale the bars)
        width = 0           # longest category name (used to align the columns)
        for item in counts:
            if item[1] > biggest:
                biggest = item[1]
            if len(item[0]) > width:
                width = len(item[0])
        for item in counts:
            bar = self.make_bar(item[1], biggest, 20)
            print("  " + self.pad(item[0], width) + " : " + bar + " (" + str(item[1]) + ")")

        # [EL-7] PERFORMANCE CHART 2: ranking of the 5 most popular clubs.
        # Section 3: bar chart of the 5 clubs with the most members
        print("\n[3] TOP 5 MOST POPULAR CLUBS (by members)")
        top = platform.top_clubs(5)
        biggest = 0
        width = 0
        for club in top:
            if club.current_members > biggest:
                biggest = club.current_members
            if len(club.name) > width:
                width = len(club.name)
        for club in top:
            bar = self.make_bar(club.current_members, biggest, 25)
            print("  " + self.pad(club.name, width) + " : " + bar + " (" + str(club.current_members) + ")")

        # [EL-7] KEY INSIGHTS: the numbers above are turned into sentences -
        #        largest category, most popular club, nearly-full clubs, clubs that
        #        need outreach, and an overall verdict.
        # [EL-5] Each insight uses a decision: none found -> positive message;
        #        some found -> list them.
        # Section 4: written conclusions drawn from the data above
        print("\n[4] PLAIN-ENGLISH INTERPRETATION")
        # Largest category (or categories if there is a tie)
        result = platform.largest_categories()
        if len(result[0]) == 1:
            print("  - The largest category is '" + result[0][0] + "' with " + str(result[1]) + " clubs.")
        elif len(result[0]) > 1:
            print("  - These categories are tied for largest with " + str(result[1]) + " clubs each: " + " / ".join(result[0]))
        # Most popular club (first item of the sorted top list)
        if len(top) > 0:
            star = top[0]
            print("  - The most popular club is '" + star.name + "' with " + str(star.current_members) + " members (" + str(round(star.fill_percent(), 1)) + "% full).")
        # Clubs that are almost full
        full_list = platform.nearly_full_clubs()
        if len(full_list) == 0:
            print("  - No club is nearly full yet. Plenty of seats across campus.")
        else:
            print("  - Nearly full (85% or more) - apply quickly:")
            for club in full_list:
                print("      * " + club.name + " (" + str(round(club.fill_percent(), 1)) + "%)")
        # Clubs that need more members
        low_list = platform.low_fill_clubs()
        if len(low_list) == 0:
            print("  - Every club is at least half full. Outreach is working well.")
        else:
            print("  - Need more outreach (under 50% full):")
            for club in low_list:
                print("      * " + club.name + " (" + str(round(club.fill_percent(), 1)) + "%)")
        # [EL-5] DECISION / [EL-7] INSIGHT: fill rate >= 70% -> 'healthy', else
        #        'moderate'. The 70% threshold is a rule chosen by the team.
        # Overall verdict based on the campus-wide fill rate (70% threshold)
        if platform.fill_rate() >= 70:
            print("  - Overall campus fill rate is healthy. Organizers should plan bigger events.")
        else:
            print("  - Overall campus fill rate is moderate. More fresher orientation drives can help.")
        self.pause()


# [EL-6] OBJECT CREATION: one DiscoveryPlatform object and one PlatformUI
#        object are created (the UI receives the platform), then run() starts.
# -----------------------------------------------------------------------------
# PROGRAM START
# Create the platform (loads data from the CSV files), create the UI around it,
# and start the main menu loop.
# -----------------------------------------------------------------------------
platform = DiscoveryPlatform()
app = PlatformUI(platform)
app.run()
