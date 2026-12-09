#%%
import numpy as np
import csv

# -- Extract Data
path = "/home/nigga/Universidad/prop/ectm/ectm_workshop_data.csv"
with open(path, mode = "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    data = list(reader)

# -- Compute data
labels = []
for label in data[0].keys():
    labels.append(label)

vectors = {
    label: [row[label] for row in data] for label in labels
}

# -- Validate Date
# ---- Conditions
"""
EGT: Read
ANTI-ICE: OFF
MAC > 0.5
N1 > 0
"""

valid_record = []
for i in range(0,len(vectors["flight"])):
    try:
        egt = vectors["egt_c"][i].strip() != "" and bool(float(vectors["egt_c"][i]))
        mach =float(vectors["mach"][i]) >= 0.5
        n1_pct =float(vectors["n1_pct"][i]) > 0
        bleed_anti_ice = vectors["bleed_anti_ice"][i] == 'OFF'
        validate_vector = [egt,mach,n1_pct,bleed_anti_ice]
        valid_record.append(all(validate_vector ))
    except ValueError as e:
        valid_record.append(False)
# -- Calculate Temperature and Pressure
gamma = 1.4

T_amb = 288.15  # K
P_amb = 101.325   # kPa
P_hb = lambda x : P_amb*((288.15-0.0065*x)/288.15)**5.25588  # kPa
P_hu = lambda x : 22.632*np.exp(-(x-11000)/6341.6)   # kPa
T_array = []
P_array = []

oat_c = np.asarray(vectors["oat_c"],dtype=float)
altitude_ft = np.asarray(vectors["altitude_ft"],dtype=float)

for index,evaluate in enumerate(valid_record,start=0):

    if evaluate is True:
        T = oat_c[index]+273.15
        T_array.append(T)
        if altitude_ft[index] >= 11000:
            P_array.append(P_hu(altitude_ft[index]))
        else:
            P_array.append(P_hb(altitude_ft[index]))
    else:
        T_array.append(bool(evaluate))
        P_array.append(bool(evaluate))

"""
Normalize Temperature and Pressure vectos with valid records incluide

Steps:
1. Estimate temperature and pressure since AOT conditions
2. Calculate theta and delta
"""

# Step 1
T_t2 = lambda x : T_amb*(1+(gamma+1)*0.5*x**2)
P_p2 = lambda x : P_amb*(1+(gamma+1)*0.5*x**2)**(gamma/(gamma-1))

# Create vectos
T_t2_array = []
P_p2_array = []

for index,evaluation in enumerate(valid_record,start=0):
    # Check valid values with valid record
    if evaluation is True: 
        T = T_t2(float(vectors["mach"][index]))
        P = P_p2(float(vectors["mach"][index]))
        T_t2_array.append(T)
        P_p2_array.append(P)
    else:
        T_t2_array.append(evaluation)
        P_p2_array.append(evaluation)

# Make numpy arrays
T_t2_array = np.asarray(T_t2_array,dtype=float)
P_p2_array = np.asarray(P_p2_array,dtype=float)

# Steṕ 2
theta = T_t2_array/T_amb
delta = P_p2_array/P_amb


# %%
