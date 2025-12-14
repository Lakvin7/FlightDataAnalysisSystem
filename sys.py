import csv
from collections import Counter
from graphics import *

data_list=[]
AirPort_Code={
    'LHR': 'London Heathrow',
    'MAD': 'Madrid Adolfo Suárez-Barajas',
    'CDG': 'Charles De Gaulle International',
    'IST': 'Istanbul Airport International',
    'AMS': 'Amsterdam Schiphol',
    'LIS': 'Lisbon Portela',
    'FRA': 'Frankfurt Main',
    'FCO': 'Rome Fiumicino',
    'MUC': 'Munich International',
    'BCN': 'Barcelona International' 
}

AirLine_Code={
    'BA': 'British Airways',
    'AF': 'Air France',
    'AY': 'Finnair',
    'KL': 'KLM',
    'SK': 'Scandinavian Airlines',
    'TP': 'TAP Air Portugal',
    'TK': 'Turkish Airlines',
    'W6': 'Wizz Air',
    'U2': 'easyJet',
    'FR': 'Ryanair',
    'A3': 'Aegean Airlines',
    'SN': 'Brussels Airlines',
    'EK': 'Emirates',
    'QR': 'Qatar Airways',
    'IB': 'Iberia',
    'LH': 'Lufthansa'
}

def load_csv(selected_csv):
    global data_list
    data_list.clear()
    with open(selected_csv,'r') as file:
        csvreader=csv.reader(file)
        try:
            header=next(csvreader)
        except StopIteration:
            return # Handle empty file
        for row in csvreader:
            if len(row) >= 10: # Ensure row has enough columns to avoid IndexError
                data_list.append(row)

def get_valid_airport_code():
    print("\n---              These are the available AirPorts               ---\n")
    for code, name in AirPort_Code.items():
        print(f'{code} - {name}')

    while True:
        print("")
        code=input("Please enter the required AirPort Code : ").strip().upper()
        if len(code) !=3:
            print("Invalid Code. Please enter 3 letter code")
        elif code not in AirPort_Code:
            print("Invalid Code")
        else:
            return code
        
def get_valid_year():
    while True:
        year = input("Enter year (YYYY): ").strip()
        if year.isdigit() and 2000 <= int(year) <= 2025:
            return int(year)
        else:
            print("Invalid year. Enter a year between 2000 and 2025.")

def process_data(data):
    outputs={
        "Total Flights (12Hours)" : 0,
        "Flights from runway 1" : 0,
        "Flights over 500M" : 0,
        "Departure From British Airway" : 0,
        "Departure in rain" : 0,
        "Average Flights per Hour" : 0,
        "Air France Percentage" : 0,
        "Delayed Departure Percentage":0,
        "Total Rain hours": set(),
        "Most Common Destination" : [],
    }

    destination_counter = Counter()
    total_delayed = 0
    total_af = 0

    for row in data:
        outputs["Total Flights (12Hours)"]+=1

        if row[8]=="1":
            outputs['Flights from runway 1']+=1

        try:
            if float(row[5])>500:
                outputs['Flights over 500M']+=1
        except ValueError:
            pass # Skip rows with invalid distance data

        if row[1].upper().startswith("BA"):
            outputs["Departure From British Airway"]+=1

        if "rain" in row[9].lower():
            outputs["Departure in rain"] +=1
            outputs['Total Rain hours'].add(row[2].split(':')[0])

        if row[1].upper().startswith("AF"):
            total_af+=1

        if row[3] > row[2]:
            total_delayed+=1

        destination_counter[row[4]]+=1

    total_flights = outputs["Total Flights (12Hours)"]
    if total_flights > 0:
        outputs["Average Flights per Hour"] = round(total_flights / 12, 2)
        outputs["Air France Percentage"] = round((total_af / total_flights) * 100, 2)
        outputs["Delayed Departure Percentage"] = round((total_delayed / total_flights) * 100, 2)
    outputs["Total Rain hours"] = len(outputs["Total Rain hours"])

    max_count = max(destination_counter.values(), default=0)
    outputs["Most Common Destination"] = [
      AirPort_Code.get(dest, dest) for dest, count in destination_counter.items() if count == max_count
    ]

    return outputs

def get_valid_airline():
    print("\n---              Available Airline Codes               ---\n")
    for code, name in AirLine_Code.items():
        print(f"{code} - {name}")

    while True:
        code = input("\nPlease enter the required Airline Code : ").strip().upper()
        if len(code) != 2:
            print("Invalid Code. Please enter a 2-character airline code.")
        elif code not in AirLine_Code:
            print("Invalid Code. Please recheck the code.")
        else:
            return code


def draw_histogram_window(flight_counts, airline_code, airport_code, year):
    win = GraphWin("Histogram", 1080, 580)
    win.setBackground("#D3D3D3")

    airline_name = AirLine_Code[airline_code]
    airport_name = AirPort_Code[airport_code]
    title = Text(Point(570, 30), f"Departures by hour for {airline_name} from {airport_name} {year}")
    title.setSize(14)
    title.setStyle("bold")
    title.draw(win)

    max_count = max(flight_counts.values(), default=1)
    bar_width = 60
    spacing = 20
    start_x = 80
    bottom_y = 450
    top_y = 100
    y_scale = (bottom_y - top_y) / max_count

    for i, hour in enumerate(sorted(flight_counts.keys())):
        x1 = start_x + i * (bar_width + spacing)
        x2 = x1 + bar_width
        bar_height = flight_counts[hour] * y_scale
        rect = Rectangle(Point(x1, bottom_y - bar_height), Point(x2, bottom_y))
        rect.setFill("#1e3d59")
        rect.setOutline("#3498db")
        rect.draw(win)

        Text(Point((x1 + x2) / 2, bottom_y - bar_height - 15), str(flight_counts[hour])).draw(win)
        Text(Point((x1 + x2) / 2, bottom_y + 15), f"{hour}:00").draw(win)

    Text(Point(570, 500), "Time Range: 00:00 → 12:00").draw(win)

    try:
        win.getMouse()
    except GraphicsError:
        print("(Window closed successfully)")
    finally:
        if not win.isClosed():
            win.close()

def prompt_and_plot_histogram(code, year, data):
    while True:
        airline_code = get_valid_airline()
        if airline_code not in AirLine_Code:
            print("Unavailable Airline code, please try again.")
        else:
            break

    hourly_counts = Counter()
    for row in data:
        if row[1].upper().startswith(airline_code):
            hour = row[2].split(':')[0]
            if hour.isdigit():
                hourly_counts[int(hour)] += 1

    draw_histogram_window(hourly_counts, airline_code, code, year)

def save_results_text(code, year, outputs):
    print(f"\n---               Flight Summary of {code}{year}                  ---\n")
    print(f"The total number of departure flights recorded in the 12-hour period is {outputs['Total Flights (12Hours)']}.")
    print(f"The total number of flights taking off from runway 1 is {outputs['Flights from runway 1']}.")
    print(f"The total number of departures of flights that are over 500 miles is {outputs['Flights over 500M']}.")
    print(f"The total number of departure flights by British Airways aircraft is {outputs['Departure From British Airway']}.")
    print(f"The total number of flights departing in rain is {outputs['Departure in rain']}.")
    print(f"The average number of departures per hour is {outputs['Average Flights per Hour']}.")
    print(f"The percentage of total departures that are Air France aircraft is {outputs['Air France Percentage']}%.")
    print(f"The percentage of flights with delayed departures is {outputs['Delayed Departure Percentage']}%.")
    print(f"The total number of hours of rain in the twelve hours is {outputs['Total Rain hours']} hours.")
    print(f"Most Common Destination(s): {', '.join(outputs['Most Common Destination'])}\n")

    with open("results.txt", "a") as f:
        f.write(f"\n--- Flight Summary: {code}{year} ---\n")
        f.write(f"The total number of departure flights recorded in the 12-hour period is {outputs['Total Flights (12Hours)']}\n")
        f.write(f"The total number of flights taking off from runway 1 is {outputs['Flights from runway 1']}\n")
        f.write(f"The total number of departures of flights that are over 500 miles is {outputs['Flights over 500M']}\n")
        f.write(f"The total number of departure flights by British Airways aircraft is {outputs['Departure From British Airway']}\n")
        f.write(f"The total number of flights departing in rain is {outputs['Departure in rain']}\n")
        f.write(f"The average number of departures per hour is {outputs['Average Flights per Hour']}\n")
        f.write(f"The percentage of total departures that are Air France aircraft is {outputs['Air France Percentage']}%\n")
        f.write(f"The percentage of flights with delayed departures is {outputs['Delayed Departure Percentage']}%\n")
        f.write(f"The total number of hours of rain in the twelve hours is {outputs['Total Rain hours']}\n")
        f.write(f"Most Common Destination(s): {', '.join(outputs['Most Common Destination'])}\n")
        f.write("=" * 60 + "\n")




def run_program():
    while True:
        code = get_valid_airport_code()
        year = get_valid_year()
        filename = f"{code}{year}.csv"

        try:
            load_csv(filename)
        except FileNotFoundError:
            print(f"'{filename}' not found.")
            continue

        outputs = process_data(data_list)
        save_results_text(code, year, outputs)
        
        prompt_and_plot_histogram(code, year, data_list)

        again = input("\nDo you want to load another file? (Y/N): ").strip().lower()
        if again != "y":
            print("\nProgram ended. Goodbye!")
            break

if __name__ == "__main__":
    run_program()
