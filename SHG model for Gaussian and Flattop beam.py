# -*- coding: utf-8 -*-
"""
Created on Wed Nov 19 12:10:00 2025

@author: TMandal
"""

import numpy as np

# ----------------------------------------------------------
# USER PARAMETERS
# ----------------------------------------------------------

P = 1.0               # total input power [W]
w0 = 900e-6            # Gaussian beam waist (1/e^2 radius) [m]
a  = 750e-6            # Flattop radius [m]

# Crystal parameters (not needed for ratio, but included for completeness)
L = 0.5e-3            # crystal length [m]
d_eff = 2.0e-12       # effective nonlinear coeff [m/V] (example: BBO ~2 pm/V)
delta_k = 0           # phase mismatch (0 for perfect PM)

# ----------------------------------------------------------
# TRANSVERSE GRID
# ----------------------------------------------------------

N = 512
size = 4*w0           # simulation window ~ large enough to contain beam
x = np.linspace(-size/2, size/2, N)
y = x.copy()
X, Y = np.meshgrid(x, y)
r2 = X**2 + Y**2
dA = (x[1]-x[0])*(y[1]-y[0])

# ----------------------------------------------------------
# GAUSSIAN BEAM INTENSITY
# ----------------------------------------------------------

I0_gauss = 2 * P / (np.pi * w0**2)
I_gauss = I0_gauss * np.exp(-2*r2/w0**2)

# ----------------------------------------------------------
# FLATTOP BEAM INTENSITY
# ----------------------------------------------------------

I0_ft = P / (np.pi * a**2)
I_flattop = I0_ft * (r2 <= a**2)

# ----------------------------------------------------------
# COMPUTE ∫ I^2 dA FOR BOTH BEAMS
# ----------------------------------------------------------

I2_gauss = np.sum(I_gauss**2) * dA
I2_ft    = np.sum(I_flattop**2) * dA

# ----------------------------------------------------------
# CONVERSION RATIO (INDEPENDENT OF CRYSTAL CONSTANTS)
# ----------------------------------------------------------

conversion_ratio = I2_ft / I2_gauss

print("\n---------------------------------------")
print("SHG Conversion Comparison (Undepleted)")
print("---------------------------------------")
print(f"Gaussian ∫I² dA  = {I2_gauss:.3e}")
print(f"Flattop  ∫I² dA  = {I2_ft:.3e}")
print(f"\nFlattop / Gaussian SHG conversion ratio = {conversion_ratio:.3f}")
print("---------------------------------------\n")
