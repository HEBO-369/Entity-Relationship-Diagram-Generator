class Table :
    def __init__ (self , name , rows):
        self.name = name ;
        self.rows = rows ;
        self.columns = list(rows[0].keys()) ;
        
    def show(self):
        col_width = {col : len(str(col)) for col in self.columns}
        for row in self.rows :
            for col in self.columns :
                col_width[col] = max(col_width[col] , len(str(row.get(col , ""))))
        header = " | ".join(str(col).ljust(col_width[col]) for col in self.columns)
        separator = "-" * len(header)
        print(f"\n---{self.name}---")
        print (header)
        print (separator)
        for row in self.rows :
            line = " | ".join(str(row.get(col,"")).ljust(col_width[col]) for col in self.columns)
            print(line)
        print("-" * len(header) + "\n")

class Engine :
    @staticmethod
    def project(table , columns):
        new_rows = []
        for row in table.rows :
            new_rows.append({col : row[col] for col in columns if col in row})
        return Table(f"{table.name}_Project" , new_rows)
    
    @staticmethod
    def select(table , col , operator , value):
        new_rows = []
        for row in table.rows :
            if col not in row :
                continue
            val = row[col]
            if (operator == "==" or operator == "=") and val == value :
                new_rows.append(row)
            elif operator == "!=" and val != value :
                new_rows.append(row)
            elif operator == ">" and val > value :
                new_rows.append(row)
            elif operator == "<" and val < value :
                new_rows.append(row)
            elif operator == ">=" and val >= value :
                new_rows.append(row)
            elif operator == "<=" and val <= value :
                new_rows.append(row)
        return Table(f"{table.name}_Select" , new_rows)
    
    @staticmethod
    def join(table1 , table2 , col1 , col2):
        new_rows = []
        for row1 in table1.rows :
            for row2 in table2.rows :
                if col1 in row1 and col2 in row2 and row1[col1] == row2[col2] :
                    new_row = {**row1}
                    for k , v in row2.items() :
                        if k != col2 and k not in new_row :
                            new_row[k] = v
                    new_rows.append(new_row)
        return Table(f"{table1.name}_Join_{table2.name}" , new_rows)
    
    @staticmethod
    def _get_hashable_row(row):
        return tuple(sorted(row.items()))
    @staticmethod
    def union(table1 , table2):
        new_rows = []
        seen_rows = set()
        for row in table1.rows + table2.rows :
            hashable_row = Engine._get_hashable_row(row)
            if hashable_row not in seen_rows :
                seen_rows.add(hashable_row)
                new_rows.append(row)
        return Table(f"{table1.name}_Union_{table2.name}" , new_rows)
    
    @staticmethod
    def difference(table1 , table2):
        new_rows = []
        table2_hashable_rows = {Engine._get_hashable_row(row) for row in table2.rows}
        for row in table1.rows :
            hashable_row = Engine._get_hashable_row(row)
            if hashable_row not in table2_hashable_rows :
                new_rows.append(row)
        return Table(f"{table1.name}_Difference_{table2.name}" , new_rows)
    @staticmethod
    def intersection(table1 , table2):
        new_rows = []
        table2_hashable_rows = {Engine._get_hashable_row(row) for row in table2.rows}
        for row in table1.rows :
            hashable_row = Engine._get_hashable_row(row)
            if hashable_row in table2_hashable_rows :
                new_rows.append(row)
        return Table(f"{table1.name}_Intersection_{table2.name}" , new_rows)
    @staticmethod
    def aggregate(table , group_col,agg_col , agg_func):
        grouped_data = {}
        for row in table.rows:
            group_value = row.get(group_col)
            if group_value is not None:
                if group_value not in grouped_data:
                    grouped_data[group_value] = []
                grouped_data[group_value].append(row.get(agg_col))
        
        new_rows = []
        for group_value, values in grouped_data.items():
            if agg_func == "sum":
                agg_value = sum(values)
            elif agg_func == "avg":
                agg_value = sum(values) / len(values) if values else 0
            elif agg_func == "min":
                agg_value = min(values)
            elif agg_func == "max":
                agg_value = max(values)
            else:
                raise ValueError(f"Unsupported aggregation function: {agg_func}")
            
            new_rows.append({group_col: group_value, f"{agg_func}_{agg_col}": agg_value})
        
        return Table(f"{table.name}_Aggregate_{agg_func}_{agg_col}", new_rows)
    
class Parser:
    @staticmethod
    def _split_args(args_str):
        args = []
        current_arg = []
        depth = 0
        for char in args_str:
            if char == '(':
                depth += 1
                current_arg.append(char)
            elif char == ')':
                depth -= 1
                current_arg.append(char)
            elif char == ',' and depth == 0:
                args.append("".join(current_arg).strip())
                current_arg = []
            else:
                current_arg.append(char)
        if current_arg:
            args.append("".join(current_arg).strip())
        return args
    
    @staticmethod
    def _parse_val(val):
        val = val.strip()
        if val.startswith('"') and val.endswith('"'):
            return val[1:-1]
        elif val.startswith("'") and val.endswith("'"):
            return val[1:-1]
        elif val.isdigit():
            return int(val)
        try:
            return float(val)
        except ValueError:
            return val
        
    @staticmethod
    def parse_query(query , tables_dict):
        query = query.strip()
        if query in tables_dict:
            return tables_dict[query]
        first_paren = query.find('(')
        if first_paren == -1:
            return Parser._parse_val(query)
        operation = query[:first_paren].strip()
        args_str = query[first_paren + 1: -1].strip()
        row_args = Parser._split_args(args_str)
        args = [Parser.parse_query(arg, tables_dict) for arg in row_args]
        
        if operation == "SELECT":
            return Engine.select(args[0] , args[1] , args[2] , args[3])
        elif operation == "PROJECT":
            return Engine.project(args[0] , args[1 : ])
        elif operation == "JOIN":
            return Engine.join(args[0] , args[1] , args[2] , args[3])
        elif operation == "UNION":
            return Engine.union(args[0] , args[1])
        elif operation == "DIFFERENCE":
            return Engine.difference(args[0] , args[1])
        elif operation == "INTERSECTION":
            return Engine.intersection(args[0] , args[1])
        elif operation == "AGGREGATE":
            return Engine.aggregate(args[0], args[1], args[2], args[3])
        else:
            raise ValueError(f"Unsupported operation: {operation}")
        
if __name__ == "__main__":
    db_json = {
        "Emp": [
            {"Id": 1, "Name": "Ali", "DeptId": 10, "Salary": 5000, "Age": 25},
            {"Id": 2, "Name": "Mona", "DeptId": 20, "Salary": 8500, "Age": 30},
            {"Id": 3, "Name": "Omar", "DeptId": 10, "Salary": 7200, "Age": 28}
        ],
        "Dept": [
            {"DeptId": 10, "DeptName": "IT"},
            {"DeptId": 20, "DeptName": "HR"}
        ]
    }
    
    tables = {k: Table(k, v) for k, v in db_json.items()}

    while True:
        query = input("Query > ").strip()
        
        if query.lower() == "exit":
            break
            
        if query:
            try:
                Parser.parse_query(query, tables).show()
            except Exception as e:
                print(f"Error: {e}")