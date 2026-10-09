from diagram import Diagram 
from graphviz import Digraph
diagram = Diagram({ "entities": [ { "name": "Employee", "attributes": [ { "name": "SSN", "isPrimaryKey": True }, { "name": "Name", "composite": ["FirstName", "LastName"] }, { "name": "Phone", "isMultiValued": True }, { "name": "Address", "composite": ["Street", "City", "State", "ZIP"] } ] }, { "name": "Department", "attributes": [ { "name": "DeptID", "isPrimaryKey": True }, { "name": "Name" }, { "name": "Location", "isMultiValued": True } ] } ], "relationships": [ { "entity1": "Employee", "entity2": "Department", "name": "Works_In", "cardinality": "N:1" } ] })

def set_entity_attributes(entity):
    entity_attributes = {'shape':'box' , 'style':'filled', 'color':'lightgrey' }
    if entity.isWeak:
        entity_attributes['peripheries'] = '2'
    return entity_attributes

def set_attribute_attributes(attribute):
    attribute_attributes = {'shape':'ellipse'}
    if attribute.isMultiValued:
        attribute_attributes['peripheries'] = '2'
    if attribute.isDerived:
        attribute_attributes['style'] = 'dashed'
    return attribute_attributes

def set_relationship_attributes(relationship):
    relationship_attributes = {'shape':'diamond'}
    if relationship.isIdentifying:
        relationship_attributes['peripheries'] = '2'
    return relationship_attributes

def get_relationship_labels(relationship):
    cardinality = relationship.cardinality.split(":")
    return cardinality[0] , cardinality[1]
    

def generate_er_diagram(data):
    diagram = Diagram(data)
    dot = Digraph(comment='ER Diagram', format='png')
    for entity in diagram.entities:
        dot.node(entity.name, entity.name, **set_entity_attributes(entity))
        for attribute in entity.attributes:
            if attribute.isPrimaryKey:
                dot.node(f'{entity.name}_{attribute.name}', f'<<U>{attribute.name}</U>>', **set_attribute_attributes(attribute))
            else:
                dot.node(f'{entity.name}_{attribute.name}', attribute.name, **set_attribute_attributes(attribute))
            if attribute.composite:
                for sub_attribute in attribute.composite:
                    dot.node(f'{entity.name}_{sub_attribute}',sub_attribute,shape = 'ellipse')
                    dot.edge(f'{entity.name}_{attribute.name}' , f'{entity.name}_{sub_attribute}' , arrowhead = 'none')
            dot.edge(entity.name, f'{entity.name}_{attribute.name}', arrowhead = 'none')
            
    for relationship in diagram.relationships:
        cardinality1 , cardinality2 = get_relationship_labels(relationship) 
        dot.node(f'{relationship.name}_{relationship.entity1}_{relationship.entity2}', relationship.name,**set_relationship_attributes(relationship))
        dot.edge(relationship.entity1, f'{relationship.name}_{relationship.entity1}_{relationship.entity2}',label = cardinality1 , arrowhead = 'none')
        dot.edge(f'{relationship.name}_{relationship.entity1}_{relationship.entity2}', relationship.entity2 , label = cardinality2 , arrowhead = 'none')
    return dot.pipe(format = "png")