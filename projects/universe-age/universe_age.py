import numpy as np
from sklearn.linear_model import LinearRegression


def approx_age(data):
    x = np.array([distance for _, _, distance in data]).reshape(-1, 1)
    y = np.array([velocity for _, velocity, _ in data])

    model = LinearRegression(fit_intercept=False)
    model.fit(x, y)

    hubble_constant = model.coef_[0]

    km_per_mpc = 3.09e13 * 1e6
    sec_per_year = 60 * 60 * 24 * 365.25

    age_years = (km_per_mpc / sec_per_year) / hubble_constant
    age_billions = age_years / 1e9

    return round(age_billions, 2)


galaxy_data = [
    ['NGC0925', 664, 9.16],
    ['NGC1326A', 1794, 16.14],
    ['NGC1365', 1594, 17.95],
    ['NGC1425', 1473, 21.88],
    ['NGC2403', 278, 3.22],
    ['NGC2541', 714, 11.22],
    ['NGC2090', 882, 11.75],
    ['NGC3031', 80, 3.63],
    ['NGC3198', 772, 13.8],
    ['NGC3351', 642, 10.0],
    ['NGC3368', 768, 10.52],
    ['NGC3621', 609, 6.64],
    ['NGC4321', 1433, 15.21],
    ['NGC4414', 619, 17.7],
    ['NGC4496A', 1424, 14.86],
    ['NGC4548', 1384, 16.22],
    ['NGC4535', 1444, 15.78],
    ['NGC4536', 1423, 14.93],
    ['NGC4639', 1403, 21.98],
    ['NGC4725', 1103, 12.36],
    ['IC4182', 318, 4.49],
    ['NGC5253', 232, 3.15],
    ['NGC7331', 999, 14.72]
]

print(f"Estimated age of the universe: {approx_age(galaxy_data)} billion years")
