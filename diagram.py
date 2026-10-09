class Attribute : 
    def __init__ (self , attribute):
        self.attribute = attribute
        self.name = None
        self.isPrimaryKey = False
        self.composite = []
        self.isMultiValued = False
        self.isWeak = False
        self.isDerived = False
        self.isPartialKey = False
        self.parse_attribute()
        
    def parse_attribute(self):
        self.parse_name()
        self.parse_primary_key()
        self.parse_composite()
        self.parse_multi_valued()
        self.parse_weak()
        self.parse_derived()
        self.parse_partial_key()
        
    def parse_name(self):
        self.name = self.attribute.get("name")
    def parse_primary_key(self):
        self.isPrimaryKey = self.attribute.get("isPrimaryKey", False)
    def parse_composite(self):
        self.composite = self.attribute.get("composite", [])
    def parse_multi_valued(self):
        self.isMultiValued = self.attribute.get("isMultiValued", False)
    def parse_weak(self):
        self.isWeak = self.attribute.get("isWeak" , False)
    def parse_derived(self):
        self.isDerived = self.attribute.get("isDerived" , False)
    def parse_partial_key(self):
        self.isPartialKey = self.attribute.get("isPartialKey" , False)

class Entity :
    def __init__ (self , entity):
        self.entity = entity
        self.name = None
        self.attributes = []
        self.isWeak = False
        self.parse_entity()
        
    def parse_entity(self):
        self.parse_name()
        self.parse_attributes()
        self.parse_weak()
    def parse_weak(self):
        self.isWeak = self.entity.get("isWeak" , False)
    def parse_name(self):
        self.name = self.entity.get("name")
    def parse_attributes(self):
        attribute_list = self.entity.get("attributes")
        for att in attribute_list :
            self.attributes.append(Attribute(att))
            
class Relationship :
    def __init__(self , relationship ):
        self.relationship = relationship
        self.entities = []
        self.attributes = []
        self.name = None 
        self.cardinalities = []
        self.isIdentifying = False
        self.parse_relationship()
        
    def parse_relationship(self):
        self.parse_name()
        self.parse_entities()
        self.parse_cardinality()
        self.parse_identifying()
        self.parse_attributes()
    def parse_identifying(self):
        self.isIdentifying = self.relationship.get("isIdentifying" , False)
    def parse_name(self):
        self.name = self.relationship.get("name")
    def parse_entities(self):
        self.entities = self.relationship.get("entities",[])
        if self.relationship.get("entity1"):
            self.entities.append(self.relationship.get("entity1"))
        if self.relationship.get("entity2"):
            self.entities.append(self.relationship.get("entity2"))
        if self.relationship.get("entity3"):
            self.entities.append(self.relationship.get("entity3"))
    def parse_attributes(self):
        attribute_list = self.relationship.get("attributes",[])
        for att in attribute_list :
            self.attributes.append(Attribute(att))
    def parse_cardinality(self):
        self.cardinalities = self.relationship.get("cardinalities",[])
        if self.relationship.get("cardinality"):
            cardinality_list = self.relationship.get("cardinality").split(":")
            for card in cardinality_list :
                self.cardinalities.append(card)

class Diagram :
    def __init__ (self , diagram):
        try:
            self.diagram = diagram
            self.entities = []
            self.relationships = []
            self.parse_diagram()
        except Exception as e:
            print(f"Error initializing Diagram: {e}")
            raise
        
    def parse_diagram(self):
        self.parse_entities()
        self.parse_relationships()
        
    def parse_entities(self):
        entity_list = self.diagram.get("entities",[])
        for ent in entity_list :
            self.entities.append(Entity(ent))
    def parse_relationships(self):
        relationship_list = self.diagram.get("relationships",[])
        for rel in relationship_list :
            self.relationships.append(Relationship(rel))