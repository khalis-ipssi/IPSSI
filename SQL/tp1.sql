-- QUESTION 1 --

SELECT
	salesman_id, 
	cust_name, 
    city
FROM customer
WHERE city = 'Paris' OR 'Rome';

-- QUESTION 2 --

SELECT
	ord_no,
    purch_amt,
    ord_date,
    customer_id,
    salesman_id
FROM orders
WHERE purch_amt BETWEEN 500 AND 4000
	AND purch_amt NOT IN ('948,50', '1983,43');


-- QUESTION 3 --

SELECT 
	c.city AS city_customer,
    c.cust_name,
    s.name AS name_salesman,
	s.city AS city_salesman,
    s.commission

FROM customer c

RIGHT JOIN salesman s ON c.city = s.city
WHERE c.city IS NULL
AND s.commission > 0.12;

-- QUESTION 4 --

SELECT
	o.ord_no,
    o.ord_date,
    o.purch_amt,
    c.cust_name,
    c.grade,
    s.salesman_id

FROM orders o

LEFT JOIN customer c ON c.customer_id = o.customer_id
LEFT JOIN salesman s ON s.salesman_id = o.salesman_id;

-- QUESTION 5 --

SELECT salesman_id FROM customer
INTERSECT
SELECT salesman_id FROM salesman
INTERSECT
SELECT salesman_id FROM orders;

-- QUESTION 6 --

-- le nom du client, la ville, le numéro de commande, la date de la commande, le montant de la commande par ordre croissant en fonction de la date de la commande afin de déterminer si l'un des clients existants a passé une commande ou non

SELECT
    c.cust_name,
    c.city,
    o.ord_no,
    o.ord_date,
    o.purch_amt
    
FROM customer c

LEFT JOIN orders o ON c.customer_id = o.customer_id

ORDER BY o.ord_date ASC;
