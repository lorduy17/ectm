
import numpy as np
import csv

"""
Data
1. Import data (.csv).
2. Compute data.
    Steps:
    1. Create Vectors.
    2. Validate data.
        CONDITIONS:
            EGT: Read
            ANTI-ICE: OFF
            MAC > 0.5
            N1 > 0
3. Calculate data.
    1. Calculate Temperature and Pressure approve data.
    2. Normalize Temperature and Pressure vectors with valid records incluide.
        Steps:
        1. Estimate temperature and pressure since AOT conditions
        2. Calculate theta and delta
    3. Fix the valid engine data validate.
        CONDITIONS:
            a: 0.8
            b: 0.5
    4. Calculate Baseline and Delta
    
"""
# Step 1
path = "ectm_workshop_data.csv"
with open(path, mode = "r", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    data = list(reader)

# Step 2
labels = []
for label in data[0].keys():
    labels.append(label)

# step 2.1
vectors = {
    label: [row[label] for row in data] for label in labels
}

# step 2.2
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

# step 3.1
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


# Step 3.2.1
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

# Step 3.2.2
theta = T_t2_array/T_amb
delta = P_p2_array/P_amb


# Step 3.3

# Create new vectors
labels = ['n1_pct','n2_pct', 'egt_c', 'wf_kgh']
temp = {label: [] for label in labels}
for label in labels:
    for index,evaluation in enumerate(valid_record,start=0):
        if evaluation is True:
            value = vectors[f'{label}'][index]
        else:
            value = evaluation
        temp[label].append(value)
    temp[label] = np.asarray(temp[label],dtype=float)


# Correct Data

data_fix = dict(
    n1=None,n2=None,egt=None,w_f=None
)
# Factor correction
a,b = 0.8,0.5 # Conditions

n = lambda x,y: x/(y**0.5) # x = N, y = theta
egt = lambda x,y: x/(y**a) # x = EGT, y = theta
w_f = lambda x,y,z: x/(y*z**b) # x = W_f, y = delta, z = theta

factor_corrections = [n,n,egt,w_f]

for index, label in enumerate(data_fix.keys()):
    factor = factor_corrections[index]
    if index < 3:
        data_fix[label] = factor(temp[labels[index]],theta)
    else:
        data_fix[label] = factor(temp[labels[index]],delta,theta)
