# SQL injection: how it works and how to stop it

SQL injection happens when an application builds a database query by pasting user input directly into the SQL text. The database cannot tell which part of the query the developer wrote and which part the user typed, so a user who types SQL syntax can change what the query does.

Take a login form that runs this query:

    SELECT * FROM users WHERE username = '<input>' AND password = '<input>'

If an attacker enters `' OR '1'='1` as the password, the condition becomes `password = '' OR '1'='1'`. Because '1'='1' is always true, the query returns every user and the attacker may be logged in as the first account in the table, often an administrator.

Attackers use injection for more than logging in. They can read whole tables of customer data, change prices or balances, and in some database setups run operating system commands on the server.

Not every injection shows results on the page. In blind SQL injection the application never displays database output, so the attacker asks yes-or-no questions instead. In boolean-based blind injection they compare how the page behaves when a condition is true or false. In time-based blind injection they add a command such as a sleep, and if the page takes five seconds longer to load, the condition was true. This is slow, but it can extract an entire database one character at a time.

The main fix is parameterised queries, also called prepared statements. The developer writes the query with placeholders, and the database driver sends the user's input separately as data. Whatever the user types is treated as a value, never as SQL code, so the attack in the login example simply looks for a password that is literally `' OR '1'='1`.

Other controls reduce the damage. Database accounts used by the application should have only the permissions they need, so an injection cannot drop tables or read unrelated data. Input validation, such as accepting only digits in a quantity field, narrows what an attacker can send. A web application firewall can block common attack strings, but it is a safety net, not a fix: attackers regularly find encodings that slip past its rules. Escaping special characters by hand is error-prone and should not be relied on.

Finally, verbose database error messages should never be shown to users. They reveal table names and query structure that make an attacker's job much easier.
