import numpy as np
import tkinter as tk
from tkinter import filedialog
import os
import matplotlib.pyplot as plt


# -----------------------------
# Function to load lineout file
# -----------------------------
def load_lineout():
    root = tk.Tk()
    root.withdraw()

    filepath = filedialog.askopenfilename(
        title="Select lineout .txt file",
        initialdir=r"C:\Users\TMandal\Desktop\253A\Analysis of Gaussian to flattop linecut",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )

    if not filepath:
        raise ValueError("No file selected.")

    print(f"\nLoaded file: {filepath}\n")

    # Independent column storage (fix for truncation)
    col1, col2, col3, col4 = [], [], [], []

    with open(filepath, "r") as f:
        lines = f.readlines()

    # Skip first 10 rows
    for line in lines[10:]:
        parts = line.strip().split()

        # Skip empty or non-numeric lines
        try:
            nums = [float(x) for x in parts]
        except:
            continue

        # Fill column values individually
        if len(nums) >= 1:
            col1.append(nums[0])
        else:
            continue  # no useful data

        if len(nums) >= 2:
            col2.append(nums[1])
        else:
            col2.append(np.nan)

        if len(nums) >= 3:
            col3.append(nums[2])
        else:
            col3.append(np.nan)

        if len(nums) >= 4:
            col4.append(nums[3])
        else:
            col4.append(np.nan)

    # Convert to numpy arrays
    x  = np.array(col1)
    Ix = np.array(col2)
    y  = np.array(col3)
    Iy = np.array(col4)

    return x, Ix, y, Iy, os.path.basename(filepath)



# -----------------------------
# Compute ∫I dx  and ∫I^2 dx dy
# -----------------------------
def compute_integrals(x, Ix, y, Iy):

    # Compute dx, dy safely: ignore NaNs
    dx = np.nanmean(np.diff(x))
    dy = np.nanmean(np.diff(y))

    # AREA under curves (NEW)
    area_x = np.nansum(Ix) * dx
    area_y = np.nansum(Iy) * dy
    
    total_area = area_x * area_y

    # SHG integrals (original calculations)
    Ix2_int = np.nansum(Ix**2) * dx
    Iy2_int = np.nansum(Iy**2) * dy

    total_I2 = Ix2_int * Iy2_int

    return total_I2, Ix2_int, Iy2_int, area_x, area_y,total_area


# -----------------------------
# Function to plot lineouts
# -----------------------------
def plot_lineout(x, Ix, y, Iy, title):

    plt.figure(figsize=(12,5))

    # X-lineout
    plt.subplot(1,2,1)
    plt.plot(x, Ix, linewidth=2)
    plt.title(f"{title}: X vs Ix")
    plt.xlabel("X (arb)")
    plt.ylabel("Intensity")
    plt.grid(True)

    # Y-lineout
    plt.subplot(1,2,2)
    plt.plot(y, Iy, linewidth=2)
    plt.title(f"{title}: Y vs Iy")
    plt.xlabel("Y (arb)")
    plt.ylabel("Intensity")
    plt.grid(True)

    plt.tight_layout()
    plt.show()



# -----------------------------
# MAIN SCRIPT
# -----------------------------

print("\nSelect GAUSSIAN beam lineout file...")
x_g, Ix_g, y_g, Iy_g, name_g = load_lineout()

print("Select FLATTOP beam lineout file...")
x_f, Ix_f, y_f, Iy_f, name_f = load_lineout()


# ---- Plot both files ----
plot_lineout(x_g, Ix_g, y_g, Iy_g, f"Gaussian ({name_g})")
plot_lineout(x_f, Ix_f, y_f, Iy_f, f"Flattop ({name_f})")


# ---- Compute integrals ----
I2_gauss, Ix2_g, Iy2_g, area_xg, area_yg, tot_area_g = compute_integrals(x_g, Ix_g, y_g, Iy_g)
I2_flat,  Ix2_f, Iy2_f, area_xf, area_yf, tot_area_ft = compute_integrals(x_f, Ix_f, y_f, Iy_f)

ratio = I2_flat / I2_gauss

area_ratio=tot_area_ft/tot_area_g
# -----------------------------
# PRINT RESULTS
# -----------------------------
print("\n=========================================")
print("      SHG Conversion Efficiency Ratio     ")
print("=========================================")

print("\n--------- AREA UNDER CURVES (NEW) ---------")
print(f"∫ Ix dx (Gaussian) = {area_xg:.4e}")
print(f"∫ Iy dy (Gaussian) = {area_yg:.4e}")
print(f"∫ Ix dx (Flattop)  = {area_xf:.4e}")
print(f"∫ Iy dy (Flattop)  = {area_yf:.4e}")
print(f"∬ I dA   (Gaussian)  = {tot_area_g:.4e}")
print(f"∬ I dA   (Flattop)  = {tot_area_ft:.4e}")

print("-------------------------------------")
print(f" FLATTOP / GAUSSIAN area ratio = {area_ratio:.4f}")
print("=========================================\n")


print("\n------- ORIGINAL SHG INTEGRALS --------")
print(f"∫ Ix^2 dx  (Gaussian) = {Ix2_g:.4e}")
print(f"∫ Iy^2 dy  (Gaussian) = {Iy2_g:.4e}")
print(f"∬ I^2 dA   (Gaussian) = {I2_gauss:.4e}")

print("-------------------------------------")
print(f"∫ Ix^2 dx  (Flattop)  = {Ix2_f:.4e}")
print(f"∫ Iy^2 dy  (Flattop)  = {Iy2_f:.4e}")
print(f"∬ I^2 dA   (Flattop)  = {I2_flat:.4e}")

print("-------------------------------------")
print(f" FLATTOP / GAUSSIAN SHG ratio = {ratio:.4f}")
print("=========================================\n")
