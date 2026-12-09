-- QUESTION 1 --

SELECT 
	ville_nom,
    ville_population_2012
	
FROM villes_france_free
ORDER BY ville_population_2012 DESC
LIMIT 12;

-- QUESTION 2 --

SELECT 
	ville_nom,
    ville_surface
	
FROM villes_france_free
ORDER BY ville_surface ASC
LIMIT 50;

-- QUESTION 3 --

SELECT 
	departement_nom AS dep_out_mer,
    departement_code
FROM departement
WHERE departement_code LIKE '97%'

-- QUESTION 4 --

SELECT
    v.ville_nom_reel,
    v.ville_population_2012,
    d.departement_nom
FROM villes_france_free v
JOIN departement d
    ON v.ville_departement = d.departement_code
ORDER BY v.ville_population_2012 DESC
LIMIT 10;

-- QUESTION 5 --

SELECT
    d.departement_nom,
    d.departement_code,
    COUNT(v.ville_id) AS nb_communes
FROM departement d
LEFT JOIN villes_france_free v
    ON d.departement_code = v.ville_departement
GROUP BY d.departement_id, d.departement_nom, d.departement_code
ORDER BY nb_communes DESC;

-- QUESTION 6 --

SELECT
    d.departement_nom,
    d.departement_code,
    SUM(v.ville_surface) AS superficie_totale
FROM departement d
JOIN villes_france_free v
    ON d.departement_code = v.ville_departement
GROUP BY d.departement_id, d.departement_nom, d.departement_code
ORDER BY superficie_totale DESC
LIMIT 10;

-- QUESTION 7 --

SELECT COUNT(*) AS nb_villes_saint
FROM villes_france_free
WHERE ville_nom_reel LIKE 'Saint%';

-- QUESTION 8 --

SELECT
    ville_nom_simple,
    COUNT(*) AS nb_occurrences
FROM villes_france_free
GROUP BY ville_nom_simple
HAVING COUNT(*) > 1
ORDER BY nb_occurrences DESC;

-- QUESTION 9 --

SELECT
    ville_nom_reel,
    ville_surface
FROM villes_france_free
WHERE ville_surface > (
    SELECT AVG(ville_surface)
    FROM villes_france_free
);

-- QUESTION 10 --

SELECT
    d.departement_nom,
    d.departement_code,
    SUM(v.ville_population_2012) AS population_totale
FROM departement d
JOIN villes_france_free v
    ON d.departement_code = v.ville_departement
GROUP BY d.departement_id, d.departement_nom, d.departement_code
HAVING population_totale > 2000000;

-- QUESTION 11 --

UPDATE villes_france_free
SET ville_nom = REPLACE(ville_nom, '-', ' ')
WHERE ville_nom LIKE 'SAINT-%';