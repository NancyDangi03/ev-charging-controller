import math
#***if else***

# battery = 72
# if battery >= 90:
#     print("Full")
# elif battery >= 50:
#     print("Good")
# else:
#     print("Charge now")

#***list in python***

batteries = [20, 10, 30, 45, 50, 60, 79]
print(batteries)
print(batteries[0])
print(len(batteries))

#***loops***

for b in batteries:
    print("battery is", b)

for b in batteries:
    if b >= 90:
        print(b, "Full")
    elif b >= 50:
        print(b, "Good")
    else:
        print(b, "Charge now")

count = 0
for b in batteries:
    if(b<50):
        count+=1

print(count)

lowest = +math.inf # plus infinity in python
for b in batteries:
    if(b<lowest):
        lowest=b

print(lowest)

#***functions***

def battery_status(b):
    if b >= 90:
        return "Full"
    elif b >= 50:
        return "Good"
    else:
        return "Charge now"

for b in batteries:
    print(battery_status(b))

def find_lowest(batteries):
    lowest = +math.inf # plus infinity in python
    for b in batteries:
        if(b<lowest):
            lowest=b
    return lowest

print(find_lowest(batteries))

def count_below(batteries, limit):
    below = 0
    for b in batteries:
        if(b < limit):
            below+=1

    return below

print(count_below(batteries, 55))

#***dictionaries***

vehicle = {"name": "va-1", "battery": 72, "departure_time": 7}
print(vehicle["name"])
print(vehicle["battery"])

vehicle["battery"]=90
print(vehicle["battery"])

#list of dictionaries
fleet = [
    {"name": "Van-1", "battery": 25, "departure_hour": 7, "waiting_min": 30},
    {"name": "Van-2", "battery": 80, "departure_hour": 9, "waiting_min": 5},
    {"name": "Van-3", "battery": 10, "departure_hour": 6, "waiting_min": 60},
]

for v in fleet:
    print(v["name"], "has", v["battery"], "percent")

for v in fleet:
    print(v["name"] + ":", battery_status(v["battery"]))

def find_most_urgent(fleet):
    most_urgent = None
    low=+math.inf
    for v in fleet:
        if(v["battery"]<low):
            low=v["battery"]
            most_urgent = v
    return most_urgent

print(find_most_urgent(fleet))

def get_urgent(fleet):
    
    urgent = []
    for v in fleet:
        if(v["battery"] < 30 and v["departure_hour"] < 8):
            urgent.append(v["name"])
    return urgent

print(get_urgent(fleet))

#***scores and sorting***

def priority_score(v, now_hour):
    hours_left = max(v["departure_hour"] - now_hour, 0.25)   # never less than 15 minutes
    return (100 - v["battery"]) + (20 / hours_left) + v["waiting_min"]*0.1

# 20 is the weight if the hrs left is very less this increases the rank by chnaging it to 100 it dosent work 

for v in fleet:
    print(v["name"] + " priority:", priority_score(v, 0))

#sorted fn -> sorted(iterable, key=None, reverse=False)
# • iterable: The sequence or collection you want to sort (Required).
# • key: A function that acts as a custom sorting criterion (Optional).
# • reverse: If set to True, the list is sorted in descending order (Optional, defaults to False).

def score_of(v):
    return priority_score(v, 0)

ranked = sorted(fleet, key=score_of, reverse=True)

for v in ranked:
    print(v["name"], round(score_of(v), 1)) #round fn -> round(number, ndigits=None) 
                                            # • number: The numeric value (int or float) you want to round.
                                            # • ndigits (Optional): The number of decimal places to round to

test = [
    {"name": "A", "battery": 50, "departure_hour": 1,  "waiting_min": 0},
    {"name": "B", "battery": 30, "departure_hour": 10, "waiting_min": 0},
]

ranked = sorted(test, key=score_of, reverse=True)
for v in ranked:
    print(v["name"], round(score_of(v), 1))
#doing it with 100 weight for the tie it makes a most urgent than b which is opposite of doing it with 20 

#***moving time forward (phase 2)***

battery = 20
for minute in range(0, 301):    # minute = 0, 1, 2 ... 120
    if minute % 30  ==0:
            print("minutes", minute, battery)
    if battery < 80:
        rate = 0.5
    elif battery >= 80:
        print("minutes", minute, battery)
        break
    battery = min(100, battery + rate)
    
def charge_one_minute(battery):
    # returns the new battery % after ONE minute of charging
    if battery < 80:
        rate = 0.5
    else:
        rate = 0.2
    return min(100, battery + rate)


def minutes_to_reach(start, target):
    # returns how many minutes of charging it takes to get from start to target
    if target > 100:
        return None            # impossible, the battery is capped at 100
    minutes = 0
    while start < target:
        start = charge_one_minute(start)
        minutes = minutes + 1
    return minutes


print(charge_one_minute(50))          # 50.5
print(charge_one_minute(90))          # 90.2
print(minutes_to_reach(20, 80))       # 120
print(minutes_to_reach(50, 50))       # 0
print(minutes_to_reach(20, 100))      # 220
print(minutes_to_reach(20, 120))      # None

charge_one_minute(battery)


def minutes_to_reach(start, target):
    # returns how many minutes of charging it takes
    for minutes in range (0,210):
        start = charge_one_minute(start)
        if start >= target:
            return minutes

print("minutes needed to reach are:", minutes_to_reach(20, 80))
