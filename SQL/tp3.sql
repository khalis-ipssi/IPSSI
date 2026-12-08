-- QUESTION 1 --

SELECT *
FROM client

WHERE prenom = 'Muriel'
  AND password = SHA1('test11');

-- QUESTION 2 --

SELECT nom
FROM commande_ligne

GROUP BY nom
HAVING COUNT(DISTINCT commande_id) > 1;

-- QUESTION 3 --

SELECT
    nom,
    GROUP_CONCAT(DISTINCT commande_id ORDER BY commande_id) AS commandes_ids

FROM commande_ligne
GROUP BY nom
HAVING COUNT(DISTINCT commande_id) > 1;

-- QUESTION 4 --

UPDATE commande_ligne
SET prix_total = quantite * prix_unitaire;

-- QUESTION 5 --

SELECT
    co.id AS commande_id,
    co.date_achat,
    cl.prenom,
    cl.nom,
    SUM(clg.prix_total) AS montant_total
FROM commande co
JOIN client cl ON co.client_id = cl.id
JOIN commande_ligne clg ON co.id = clg.commande_id
GROUP BY co.id, co.date_achat, cl.prenom, cl.nom;

-- QUESTION 6 --

UPDATE commande co
SET cache_prix_total = (
    SELECT COALESCE(SUM(prix_total), 0)
    FROM commande_ligne clg
    WHERE clg.commande_id = co.id
);

-- QUESTION 7 --

SELECT
    DATE_FORMAT(date_achat, '%Y-%m') AS mois,
    SUM(cache_prix_total) AS montant_global
FROM commande
GROUP BY DATE_FORMAT(date_achat, '%Y-%m')
ORDER BY mois;

-- QUESTION 8 --

SELECT
    cl.id,
    cl.prenom,
    cl.nom,
    SUM(co.cache_prix_total) AS montant_total
FROM client cl
JOIN commande co ON cl.id = co.client_id
GROUP BY cl.id, cl.prenom, cl.nom
ORDER BY montant_total DESC
LIMIT 10;

-- QUESTION 9 --

SELECT
    date_achat,
    SUM(cache_prix_total) AS montant_total
FROM commande
GROUP BY date_achat
ORDER BY date_achat;

-- QUESTION 10 --

ALTER TABLE commande
ADD COLUMN category INT;

-- QUESTION 11 --
UPDATE commande
SET category = CASE
    WHEN cache_prix_total < 200 THEN 1
    WHEN cache_prix_total BETWEEN 200 AND 500 THEN 2
    WHEN cache_prix_total > 500 AND cache_prix_total <= 1000 THEN 3
    WHEN cache_prix_total > 1000 THEN 4
END;

-- QUESTION 12 --

CREATE TABLE commande_category (
    id INT UNSIGNED NOT NULL PRIMARY KEY,
    descriptif VARCHAR(255) NOT NULL
);

-- QUESTION 13 --

INSERT INTO commande_category (id, descriptif) VALUES
(1, 'Commandes de moins de 200€'),
(2, 'Commandes entre 200€ et 500€'),
(3, 'Commandes entre 500€ et 1.000€'),
(4, 'Commandes supérieures à 1.000€');

-- QUESTION 14 --

DELETE FROM commande_ligne
WHERE commande_id IN (
    SELECT id
    FROM commande
    WHERE date_achat < '2019-02-01'
);

DELETE FROM commande
WHERE date_achat < '2019-02-01';