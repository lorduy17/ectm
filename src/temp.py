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
        1. BASELINE CONDITIONS:
            quadratic fit of corrected EGT
            N1_base = N_1 fixed − 88
            N2, W_F = f(N1_base) in first 25 valid flights.
        2. Delta.
            1. flighs < 26
            2. flights > 25
                Smooth Fit
"""
# Step 1
path = "src/ectm_workshop_data.csv"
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
mask = np.asarray(valid_record,dtype=bool)

# step 3
gamma = 1.4

T_amb = 288.15  # K
P_amb = 101.325   # kPa
P_hb = lambda x : P_amb*((288.15-0.0065*x)/288.15)**5.25588  # kPa
P_hu = lambda x : 22.632*np.exp(-(x-11000)/6341.6)   # kPa

T_t2 = lambda x : T_amb*(1+(gamma+1)*0.5*x**2)
P_p2 = lambda x : P_amb*(1+(gamma+1)*0.5*x**2)**(gamma/(gamma-1))

oat_c = np.asarray(vectors["oat_c"],dtype=float)[mask]
altitude_ft = np.asarray(vectors["altitude_ft"],dtype=float)[mask]
mach = np.asarray(vectors["mach"],dtype=float)[mask]

theta = T_t2(mach)/T_amb
delta = P_p2(mach)/P_amb

# Create new vectors


labels = ['n1_pct','n2_pct', 'egt_c', 'wf_kgh']
temp = {}
for label in labels:
    temp[label] = []
    for is_valid,value in zip(mask,vectors[label]):
        if is_valid:
            value = value + 273.15 if label == "ect_c" else value
            temp[label] = np.append(temp[label],float(value))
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
    if label == "w_f":
        data_fix[label] = factor(temp[labels[index]],delta,theta)
    else:
        data_fix[label] = factor(temp[labels[index]],theta)

# step 4.1
f = lambda a,b,c,x: a*x**2 + b*x + c

percent = lambda meas,base : (meas-base)/base*100
unit = lambda meas,base : meas-base

Delta_funcs = dict(
    egt=unit,
    n=percent,
    w_f=percent
)
    
baseline = {}
baseline_meas = {}
Delta = {}
coefficients = {}

for label in data_fix.keys():
    baseline[label] = []
    baseline_meas[label] = []
    Delta[label] = []
    coefficients[label] = []


# Step 4.1, 4.2.1
flights = 25 # baseline conditions, incluide in 4.2.1

for lap,key in enumerate(baseline_meas.keys()):
    if lap < 1:
        baseline_meas[key] = np.asarray(data_fix[key][:flights],dtype=float)
        baseline[key] = baseline_meas[key] - 88.0
        Delta[key] = baseline[key]

    else:
        baseline_meas[key][:flights] = data_fix[key][:flights]
        meas = baseline_meas[key]
        coeff = np.polyfit(baseline_meas["n1"],meas,2)
        a,b,c = coeff
        baseline[key] = f(a,b,c,Delta["n1"])
        base = baseline[key]
        # Delta
        if key == "n1":
            None
        else:
            if "n" in key.casefold():
                Delta[key] = Delta_funcs["n"](meas, base)
            elif "egt" in key:
                Delta[key] = Delta_funcs["egt"](meas, base)
            elif "w_f" in key:
                Delta[key] = Delta_funcs["w_f"](meas, base)
        
# Step 4.2.2
alpha = 0.2
s = lambda x,last: alpha*x+(1-alpha)*last

for lap,key in enumerate(Delta.keys()):
    if lap < 1:
        Delta[key] = np.append(Delta[key],(data_fix["n1"][flights:]))
    else:
        for value in Delta["n1"][flights:]:
            last = Delta[key][-1]
            Delta[key] = np.append(Delta[key],(s(value,last)))
    if key == 'egt':
        Delta[key] = Delta[key] - 273
debug = """
Check ectm values, values don't have sens
"""