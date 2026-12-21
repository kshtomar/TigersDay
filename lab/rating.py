import numpy as np

ELO = 400 / np.log(10)


# Bradley-Terry gains over anchor with standard errors
# results is a dictionary from who played who to their match results
# linear lets Mysore advantage change with the pair's mean strength
def rate(results, anchor, linear=False):
    names = sorted({name for players in results for name in players} - {anchor})
    differences, totals, wins = [], [], []
    for (first, second), rows in results.items():
        differences += [[(name == first) - (name == second) for name in names]] * len(rows)
        totals += [[(name == first) + (name == second) for name in names]] * len(rows)
        wins += rows
    differences, totals, wins = np.array(differences, dtype=float), np.array(totals, dtype=float), np.array(wins)
    # first plays British, then Mysore
    sides = np.array([-1.0, 1.0])

    fit = np.zeros(len(names) + 1 + linear)
    step = np.inf
    while np.abs(step).max() > 1e-9:
        strengths, mysore = fit[: len(names)], fit[len(names)]
        slope = fit[-1] if linear else 0.0
        mean = totals @ strengths / 2
        advantage = mysore + slope * mean
        chances = 1 / (1 + np.exp(-((differences @ strengths)[:, None] + sides * advantage[:, None])))
        # each game's logit by parameter
        games = differences[:, None, :] + sides[:, None] * slope * totals[:, None, :] / 2
        games = np.concatenate([games, np.broadcast_to(sides[:, None], (len(wins), 2, 1))], axis=2)
        if linear:
            games = np.concatenate([games, (sides * mean[:, None])[..., None]], axis=2)
        hessian = np.einsum("sgi,sg,sgj->ij", games, chances * (1 - chances), games)
        surprises = np.einsum("sgi,sg->si", games, wins - chances)
        # the slope has no gradient while all strengths are equal
        step = np.linalg.lstsq(hessian, surprises.sum(axis=0))[0]
        fit += step
    # in case two games from the same seed are not independent
    errors = np.sqrt((np.linalg.solve(hessian, surprises.T) ** 2).sum(axis=1))
    # the slope is Elo per Elo
    scale = np.append(np.full(len(names) + 1, ELO), [1.0] * linear)
    values = list(zip(scale * fit, scale * errors))
    # Mysore advantage at the anchor's strength, then its slope
    return dict(zip(names, values)), *values[len(names):]
