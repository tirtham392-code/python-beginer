import numpy as np
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog
import os
from scipy.optimize import curve_fit

# Set font sizes for all plot elements
plt.rcParams['font.size'] = 22
plt.rcParams['axes.labelsize'] = 22
plt.rcParams['legend.fontsize'] = 18
plt.rcParams['xtick.labelsize'] = 22
plt.rcParams['ytick.labelsize'] = 22

def load_two_sections(file_path):
    """Load X–Xlinecut and Y–Ylinecut even if they have different row counts."""
    X_vals, X_linecut_vals = [], []
    Y_vals, Y_linecut_vals = [], []

    with open(file_path, 'r') as f:
        for line in f:
            parts = line.split()
            # X section (first 2 columns)
            try:
                if len(parts) >= 2:
                    x = float(parts[0])
                    xl = float(parts[1])
                    X_vals.append(x)
                    X_linecut_vals.append(xl)
            except ValueError:
                pass
            # Y section (last 2 columns)
            try:
                if len(parts) >= 4:
                    y = float(parts[2])
                    yl = float(parts[3])
                    Y_vals.append(y)
                    Y_linecut_vals.append(yl)
            except ValueError:
                pass

    # Convert µm → mm
    X_vals = np.array(X_vals) / 1000.0
    Y_vals = np.array(Y_vals) / 1000.0

    return X_vals, np.array(X_linecut_vals), Y_vals, np.array(Y_linecut_vals)

def smooth_curve(x, y, window_size=10):
    y_smooth = np.zeros_like(y)
    for i in range(len(y)):
        start = max(0, i - window_size // 2)
        end = min(len(y), i + window_size // 2 + 1)
        y_smooth[i] = np.mean(y[start:end])
    return x, y_smooth

def gaussian(x, a, x0, sigma):
    return a * np.exp(-(x-x0)**2 / (2 * sigma**2))

def dirac_delta_flattop(x, a, x0, sigma):
    return a / (1 + ((x-x0)/sigma)**2)

def plot_data(X1, X_linecut1, Y1, Y_linecut1, X2, X_linecut2, Y2, Y_linecut2):
    X1, X_linecut1_smooth = smooth_curve(X1, X_linecut1)
    Y1, Y_linecut1_smooth = smooth_curve(Y1, Y_linecut1)
    X2, X_linecut2_smooth = smooth_curve(X2, X_linecut2)
    Y2, Y_linecut2_smooth = smooth_curve(Y2, Y_linecut2)

#%% for 16 uJ  
    X1=X1-2.4
    X2=X2-2.45
    Y1=Y1-0.6
    Y2=Y2-0.6
 
#%% for 116 uJ  
    # X1=X1-1.9
    # X2=X2-1.8
    # Y1=Y1+0.6
    # Y2=Y2+0.6
    
#%%    # Fit Gaussian to X and Y linecuts
    popt1, pcov1 = curve_fit(gaussian, X1, X_linecut1_smooth/np.max(X_linecut1_smooth), p0=[1, 0, 0.5])
    popt2, pcov2 = curve_fit(gaussian, Y1, Y_linecut1_smooth/np.max(Y_linecut1_smooth), p0=[1, 0, 0.5])
    
    # === Compute FWHM and w0 from Gaussian fits ===
    def compute_gaussian_widths(popt):
        _, _, sigma = popt
        FWHM = 2 * np.sqrt(2 * np.log(2)) * sigma   # FWHM
        w0 = 2 * sigma   #np.sqrt(2) * sigma                     # 1/e^2 radius (beam waist)
        return FWHM, w0
    
    FWHM_X, w0_X = compute_gaussian_widths(popt1)
    FWHM_Y, w0_Y = compute_gaussian_widths(popt2)
    
    print("\n===== Gaussian Fit Results =====")
    print(f"X linecut: FWHM = {FWHM_X:.3f} mm, w0 = {w0_X:.3f} mm")
    print(f"Y linecut: FWHM = {FWHM_Y:.3f} mm, w0 = {w0_Y:.3f} mm")
    print("================================\n")


    # Fit Dirac Delta Flattop to X and Y linecuts
    popt3, pcov3 = curve_fit(dirac_delta_flattop, X2, X_linecut2_smooth/np.max(X_linecut2_smooth), p0=[1, 0, 0.5])
    popt4, pcov4 = curve_fit(dirac_delta_flattop, Y2, Y_linecut2_smooth/np.max(Y_linecut2_smooth), p0=[1, 0, 0.5])

    plt.figure(figsize=(8, 6))
    # plt.plot(X1, X_linecut1/np.max(X_linecut1),lw=3, label='No phasemap')
    # plt.plot(X2, X_linecut2/np.max(X_linecut2),lw=3, label='Phasemap applied')
    plt.plot(X1, X_linecut1_smooth*sum(X_linecut2_smooth)/sum(X_linecut1_smooth)/92, label='No Phasemap', lw=3, linestyle='--')
    plt.plot(X2, X_linecut2_smooth*sum(X_linecut2_smooth)/sum(X_linecut2_smooth)/92, label='Phasemap applied', lw=3, linestyle='--')
    x_fit = np.linspace(-2, 2, 100)
    plt.plot(x_fit, gaussian(x_fit, *popt1), label='Gaussian fit', linestyle=':')
    # plt.plot(x_fit, dirac_delta_flattop(x_fit, *popt3), label='Dirac Delta Flattop fit', linestyle=':')
    plt.xlabel("X (mm)")
    plt.ylabel("Intensity (a.u.)")
    plt.title("X linecut",fontsize=25)
    plt.axis([-2, 2, 0, 1.2])
    plt.legend(loc='upper right')
    plt.grid(True)

    plt.figure(figsize=(8, 6))
    # plt.plot(Y1, Y_linecut1/np.max(Y_linecut1),lw=3, label='No phasemap: Gaussian')
    # plt.plot(Y2, Y_linecut2/np.max(Y_linecut2), lw=3,label='Phasemap applied: Flattop')
    # plt.plot(Y1, Y_linecut1_smooth/np.max(Y_linecut1_smooth), label='No Phasemap', lw=3,linestyle='--')
    # plt.plot(Y2, Y_linecut2_smooth/np.max(Y_linecut1_smooth), label='Phasemap applied', lw=3,linestyle='--')
    plt.plot(Y1, Y_linecut1_smooth*sum(Y_linecut2_smooth)/sum(Y_linecut1_smooth)/95, label='No Phasemap', lw=3,linestyle='--')
    plt.plot(Y2, Y_linecut2_smooth*sum(Y_linecut2_smooth)/sum(Y_linecut2_smooth)/95, label='Phasemap applied', lw=3,linestyle='--')
    print('sum1=',sum(Y_linecut1_smooth))
    print('sum2=',sum(Y_linecut2_smooth))
    plt.plot(x_fit, gaussian(x_fit, *popt2), label='Gaussian fit', linestyle=':')
    # plt.plot(x_fit, dirac_delta_flattop(x_fit, *popt4), label='Dirac Delta Flattop fit', linestyle=':')
    plt.xlabel("Y (mm)")
    plt.ylabel(" Intensity (a.u.)")
    plt.title("Y linecut",fontsize=25)
    plt.axis([-2, 2, 0, 1.2])
    plt.legend(loc='upper right')
    plt.grid(True)

    plt.show()

def main():
    plt.rcParams['font.size'] = 16 

    # Hide Tkinter main window
    root = tk.Tk()
    root.withdraw()

    # Let user pick files
    file_paths = []
    for i in range(2):
        file_path = filedialog.askopenfilename(
            title=f"Select file {i+1}",
            filetypes=[("Text Files", "*.txt")]
        )
        if not file_path:
            raise ValueError("Please select a file.")
        file_paths.append(file_path)

    try:
        X1, X_linecut1, Y1, Y_linecut1 = load_two_sections(file_paths[0])
        X2, X_linecut2, Y2, Y_linecut2 = load_two_sections(file_paths[1])
        plot_data(X1, X_linecut1, Y1, Y_linecut1, X2, X_linecut2, Y2, Y_linecut2)
    except Exception as e:
        print(f"Error loading files: {str(e)}")

if __name__ == "__main__":
    main()