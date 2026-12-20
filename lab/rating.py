import numpy as np

ELO = 400 / np.log(10)


# Bradley-Terry gains over anchor with standard errors, from match rows by (first, second)
def rate(matches, anchor):
    names = sorted({name for players in matches for name in players} - {anchor})
    games, wins = [], []
    for (first, second), rows in matches.items():
        strength = [(name == first) - (name == second) for name in names]
        # first plays British, then Mysore
        games += [[strength + [-1], strength + [1]]] * len(rows)
        wins += rows
    games, wins = np.array(games, dtype=float), np.array(wins)

    fit = np.zeros(len(names) + 1)
    step = np.inf
    while np.abs(step).max() > 1e-9:
        chances = 1 / (1 + np.exp(-games @ fit))
        hessian = np.einsum("sgi,sg,sgj->ij", games, chances * (1 - chances), games)
        surprises = np.einsum("sgi,sg->si", games, wins - chances)
        step = np.linalg.solve(hessian, surprises.sum(axis=0))
        fit += step
    # a seed's two games are not independent
    errors = np.sqrt((np.linalg.solve(hessian, surprises.T) ** 2).sum(axis=1))
    *ratings, mysore = zip(ELO * fit, ELO * errors)
    return dict(zip(names, ratings)), mysore
