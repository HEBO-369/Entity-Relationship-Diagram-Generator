# ER Diagram Generator

Describe your database in plain English, and get a professional ER diagram, the database tables behind it, and a small query engine to play with your data. No drawing tools, no SQL setup, everything runs in your browser.

## What you can do with it

- Write a normal description of your system (a university, a company, a shop) and get a full ER diagram in seconds.
- Paste your own JSON instead, if you already know exactly what you want.
- Convert the diagram into real database tables with primary and foreign keys drawn out for you.
- Load sample data and run queries (select, join, filter, aggregate) right in the app.
- Download everything as PNG images.

## 1. Describe your database in plain words

Open the **Prompt Input** tab and just explain your system the way you would to a friend. Mention what things exist (students, courses, departments), what you know about each one, and how they connect.

![Writing a description of a university database](images/01-prompt-input.png)

Hit **Generate ER Diagram** and the app thinks like a database designer for you.

## 2. Get your ER diagram

The diagram appears right under your text. It speaks proper ER notation, so it is ready for homework, documentation, or a design review:

- Primary keys are **underlined**, partial keys get a dashed underline.
- Weak entities and identifying relationships have a double border.
- Multi-valued attributes get a double oval, derived ones a dashed oval.
- Composite attributes branch out into their parts.
- Binary and ternary relationships with `1`, `N`, `M` cardinalities are all supported.

Pan and zoom to explore big diagrams, then download the result as a PNG.

![The generated ER diagram for the university example](images/02-er-diagram.png)

## 3. Turn it into database tables

Switch to the **Relational Model** tab and press **Generate Relational Schema**. The app converts your diagram into actual tables: primary keys, foreign keys, relationship tables, and separate tables for multi-valued attributes, with red arrows showing exactly how the tables connect.

![The relational schema generated from the same diagram](images/04-relational-model.png)

This is the same university example, now as a real database design you could build in any DBMS.

## More ways to use it

### Bring your own JSON

If you prefer full control, skip the AI and paste your diagram definition directly in the **JSON Input** tab. A complete example is already filled in, so you can tweak it and see the result immediately.

![Pasting a diagram as JSON](images/03-json-input.png)

### Play with the built-in query engine

The **Query Engine** tab is a mini database inside the app. Paste your tables as JSON (sample university data is included), then build queries with one-click templates: `SELECT`, `PROJECT`, `JOIN`, `UNION`, `INTERSECT`, `DIFFERENCE`, `AGGREGATE`. Queries can be nested, and results show up as a table.

Here we join students with their enrollments and keep only the ones who got an A:

![Running a query on sample data](images/05-query-engine.png)

## Run it yourself

You need Python 3.9+, Graphviz, and a free Google Gemini API key for the prompt feature.

```bash
sudo apt install graphviz        # the diagram engine
pip install streamlit pillow plotly graphviz python-dotenv google-generativeai
echo "GEMINI_API_KEY=your_key_here" > .env
streamlit run app.py
```

Then open http://localhost:8501 and start describing your database.
