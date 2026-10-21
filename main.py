from diagram import Diagram 
from graphviz import Digraph

def set_entity_attributes(entity):
    entity_attributes = {'shape':'box' , 'style':'filled', "fillcolor": "lightblue"}
    if entity.isWeak:
        entity_attributes['peripheries'] = '2'
    return entity_attributes

def set_attribute_attributes(attribute):
    attribute_attributes = {'shape':'ellipse'}
    if attribute.isMultiValued:
        attribute_attributes['peripheries'] = '2'
    if attribute.isDerived:
        attribute_attributes['style'] = 'dashed'
    if attribute.isPrimaryKey:
        attribute_attributes['fontname'] = 'Helvetica-Bold'
    return attribute_attributes

def set_relationship_attributes(relationship):
    relationship_attributes = {'shape':'diamond', "style":"filled", "fillcolor": "lightgreen"}
    if relationship.isIdentifying:
        relationship_attributes['peripheries'] = '2'
    return relationship_attributes
    

def generate_er_diagram(data):
    diagram = Diagram(data)
    dot = Digraph(comment='ER Diagram')
    for entity in diagram.entities:
        dot.node(entity.name, entity.name, **set_entity_attributes(entity))
        for attribute in entity.attributes:
            if attribute.isPrimaryKey:
                dot.node(f'{entity.name}_{attribute.name}', f'<<U>{attribute.name}</U>>', **set_attribute_attributes(attribute))
            elif attribute.isPartialKey:
                name = attribute.name
                dashes = "╌" * len(name)
                label = f'''<
                    <TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="0">
                        <TR><TD>{name}</TD></TR>
                        <TR><TD><FONT POINT-SIZE="12">{dashes}</FONT></TD></TR>
                    </TABLE>
                >'''
                dot.node(
                    f'{entity.name}_{name}',
                    label,
                    **set_attribute_attributes(attribute)
                )
            else:
                dot.node(f'{entity.name}_{attribute.name}', attribute.name, **set_attribute_attributes(attribute))
            if attribute.composite:
                for sub_attribute in attribute.composite:
                    dot.node(f'{entity.name}_{sub_attribute}',sub_attribute,shape = 'ellipse')
                    dot.edge(f'{entity.name}_{attribute.name}' , f'{entity.name}_{sub_attribute}' , arrowhead = 'none')
            dot.edge(entity.name, f'{entity.name}_{attribute.name}', arrowhead = 'none')
            
    for relationship in diagram.relationships:
        key = f"{relationship.name}"
        for entity in relationship.entities:
            key += f"_{entity}"
        dot.node(key, relationship.name,**set_relationship_attributes(relationship))
        for i , entity  in enumerate(relationship.entities):
            if(i%2):
                dot.edge(entity, key ,label = relationship.cardinalities[i] , arrowhead = 'none')
            else:
                dot.edge(key,entity ,label = relationship.cardinalities[i] , arrowhead = 'none')
        for attribute in relationship.attributes:
            dot.node(f'{key}_{attribute.name}', attribute.name, **set_attribute_attributes(attribute))
            if attribute.composite:
                for sub_attribute in attribute.composite:
                    dot.node(f'{key}_{attribute.name}_{sub_attribute}',sub_attribute,shape = 'ellipse')
                    dot.edge(f'{key}_{attribute.name}' , f'{key}_{attribute.name}_{sub_attribute}' , arrowhead = 'none')
            dot.edge(key, f'{key}_{attribute.name}', arrowhead = 'none')
    return dot



### PART 2 ###

def generate_relational_model(tables):
    dot = Digraph('Relational_Model', format='png')
    dot.attr(rankdir='LR', nodesep='0.8', ranksep='1.5')
    dot.attr('node', shape='plaintext')

    for table in tables:
        table_name = table["name"]
        
        html = f'''<
        <TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="6" BGCOLOR="#F8F9FA">
            <TR><TD BGCOLOR="#007BFF"><FONT COLOR="white"><B>{table_name}</B></FONT></TD></TR>
        '''
        
        for attr in table["attributes"]:
            attr_name = attr["name"]
            
            if attr.get("is_pk") and attr.get("is_fk"):
                display_name = f"<U>{attr_name}</U> (PK, FK)"
            elif attr.get("is_pk"):
                display_name = f"<U>{attr_name}</U> (PK)"
            elif attr.get("is_fk"):
                display_name = f"{attr_name} (FK)"
            else:
                display_name = attr_name
                
            port = f'PORT="{attr_name}"'
            html += f'<TR><TD {port}>{display_name}</TD></TR>\n'
            
        html += '</TABLE>>'
        dot.node(table_name, html)

    for table in tables:
        table_name = table["name"]
        for attr in table["attributes"]:
            if attr.get("is_fk") and attr.get("ref_table") and attr.get("ref_pk"):
                fk_name = attr["name"]
                target_table = attr["ref_table"]
                target_pk = attr["ref_pk"]
                
                if table_name == target_table:
                    dot.edge(
                        f"{table_name}:{fk_name}:e", 
                        f"{target_table}:{target_pk}:e",
                        color="#DC3545", 
                        penwidth="2.0",
                        arrowhead="normal"
                    )
                else:
                    dot.edge(
                        f"{table_name}:{fk_name}:e", 
                        f"{target_table}:{target_pk}:w",
                        color="#DC3545", 
                        penwidth="2.0",
                        arrowhead="normal"
                    )

    return dot