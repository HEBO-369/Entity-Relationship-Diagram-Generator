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
            
            
            
            
            
### PART 2 ###
class Tables:
    def __init__(self, diagram):
        self.diagram = diagram
        self.multi_valued_attributes = []
        self.tables = self.get_tables()

    def get_entity_by_name(self, entity_name):
        for entity in self.diagram.entities:
            if entity.name == entity_name:
                return entity
        return None

    def get_primary_keys(self, entity_name):
        entity = self.get_entity_by_name(entity_name)
        prime = []
        for attribute in entity.attributes:
            if attribute.composite and (attribute.isPrimaryKey or attribute.isPartialKey):
                prime.extend(attribute.composite)
            elif attribute.isPrimaryKey or attribute.isPartialKey:
                prime.append(attribute.name)
        return prime

    def get_tables(self):
        tables_dict = {}
        # Split entities into tables
        for entity in self.diagram.entities:
            table = {
                "name": entity.name,
                "attributes": []
            }
            for attribute in entity.attributes:
                if attribute.isDerived:
                    continue

                if attribute.isMultiValued:
                    self.multi_valued_attributes.append({
                        "entity": entity.name,
                        "attribute": attribute
                    })
                    continue

                if attribute.composite:
                    prime = attribute.isPrimaryKey or attribute.isPartialKey
                    for sub_attribute in attribute.composite:
                        table["attributes"].append({
                            "name": sub_attribute,
                            "is_pk": prime,
                            "is_fk": False,
                            "ref_table": None,
                            "ref_pk": None,
                            "fk_group": None
                        })
                    continue

                table["attributes"].append({
                    "name": attribute.name,
                    "is_pk": attribute.isPrimaryKey or attribute.isPartialKey,
                    "is_fk": False,
                    "ref_table": None,
                    "ref_pk": None,
                    "fk_group": None
                })

            tables_dict[entity.name] = table
            
        # Split multi-valued attributes into separate tables
        for item in self.multi_valued_attributes:
            ent_name = item["entity"]
            attr = item["attribute"]
            mv_table_name = f"{ent_name}_{attr.name}"
            
            mv_table = {
                "name": mv_table_name,
                "attributes": []
            }
            
            pks = self.get_primary_keys(ent_name)
            for pk in pks:
                mv_table["attributes"].append({
                    "name": f"{ent_name}_{pk}",
                    "is_pk": True,
                    "is_fk": True,
                    "ref_table": ent_name,
                    "ref_pk": pk,
                    "fk_group": mv_table_name
                })
                
            mv_table["attributes"].append({
                "name": attr.name,
                "is_pk": True,
                "is_fk": False,
                "ref_table": None,
                "ref_pk": None,
                "fk_group": None
            })
            tables_dict[mv_table_name] = mv_table
        # Split relationships into tables
        for relationship in self.diagram.relationships:
            is_many_to_many_or_ternary = True
            count_ones = sum(1 for c in relationship.cardinalities if c == "1")
            
            if count_ones > 0 and len(relationship.entities) == 2:
                is_many_to_many_or_ternary = False

            if is_many_to_many_or_ternary:
                rel_table = {
                    "name": relationship.name,
                    "attributes": []
                }
                for i, ent_name in enumerate(relationship.entities):
                    pks = self.get_primary_keys(ent_name)
                    prefix = f"{ent_name}{i+1}" if relationship.entities.count(ent_name) > 1 else ent_name
                    for pk in pks:
                        rel_table["attributes"].append({
                            "name": f"{prefix}_{pk}",
                            "is_pk": True,
                            "is_fk": True,
                            "ref_table": ent_name,
                            "ref_pk": pk,
                            "fk_group": f"{relationship.name}_{ent_name}_{i}"
                        })
                for attribute in relationship.attributes:
                    if attribute.isDerived:
                        continue
                    if attribute.composite:
                        for sub_name in attribute.composite:
                            rel_table["attributes"].append({
                                "name": sub_name,
                                "is_pk": False,
                                "is_fk": False,
                                "ref_table": None,
                                "ref_pk": None,
                                "fk_group": None
                            })
                    else:
                        rel_table["attributes"].append({
                            "name": attribute.name,
                            "is_pk": False,
                            "is_fk": False,
                            "ref_table": None,
                            "ref_pk": None,
                            "fk_group": None
                        })
                tables_dict[relationship.name] = rel_table

            else:
                n_index = -1
                one_index = -1
                
                for i, card in enumerate(relationship.cardinalities):
                    if card in ["N", "M", "P"]:
                        n_index = i
                    elif card == "1":
                        one_index = i

                target_entity_name = relationship.entities[n_index] if n_index != -1 else relationship.entities[0]
                source_entity_name = relationship.entities[one_index] if one_index != -1 else relationship.entities[1]

                if target_entity_name in tables_dict:
                    target_entity_obj = self.get_entity_by_name(target_entity_name)
                    is_target_weak = target_entity_obj.isWeak if target_entity_obj else False
                    
                    prefix = relationship.name if source_entity_name == target_entity_name else source_entity_name
                    
                    source_pks = self.get_primary_keys(source_entity_name)
                    for pk in source_pks:
                        tables_dict[target_entity_name]["attributes"].append({
                            "name": f"{prefix}_{pk}",
                            "is_pk": is_target_weak or relationship.isIdentifying,
                            "is_fk": True,
                            "ref_table": source_entity_name,
                            "ref_pk": pk,
                            "fk_group": relationship.name
                        })
                    
                    for attribute in relationship.attributes:
                        if attribute.isDerived:
                            continue
                        if attribute.composite:
                            for sub_name in attribute.composite:
                                tables_dict[target_entity_name]["attributes"].append({
                                    "name": sub_name,
                                    "is_pk": False,
                                    "is_fk": False,
                                    "ref_table": None,
                                    "ref_pk": None,
                                    "fk_group": None
                                })
                        else:
                            tables_dict[target_entity_name]["attributes"].append({
                                "name": attribute.name,
                                "is_pk": False,
                                "is_fk": False,
                                "ref_table": None,
                                "ref_pk": None,
                                "fk_group": None
                            })

        self.tables = list(tables_dict.values())
        return self.tables