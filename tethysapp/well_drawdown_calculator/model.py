import numpy as np
from scipy.special import exp1

def calculate_drawdown(pumping_rate, transmissivity, storativity, time_days, distances):
    """
    Calculates groundwater drawdown using the Theis Equation.
    
    Args:
        pumping_rate (float): Q in m^3/day
        transmissivity (float): T in m^2/day
        storativity (float): S (dimensionless)
        time_days (float): t in days
        distances (np.array): radial distances from the well in meters
        
    Returns:
        np.array: Drawdown (s) in meters at each distance.
    """
    # Safety check to avoid division by zero if time is 0
    if time_days <= 0:
        return np.zeros_like(distances)

    # u = (r^2 * S) / (4 * T * t)
    u = (distances**2 * storativity) / (4 * transmissivity * time_days)
    
    # Theis equation: s = (Q / (4 * pi * T)) * W(u)
    # exp1(u) is the Exponential Integral, mathematically equivalent to the Well Function W(u)
    drawdown = (pumping_rate / (4 * np.pi * transmissivity)) * exp1(u)
    
    return drawdown
