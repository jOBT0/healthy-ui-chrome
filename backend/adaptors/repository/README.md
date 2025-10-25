everything related to our database goes here 

the general pattern that we have outlined is 
[entity type]/dao.py 
[entity type]/moodel.py 

DAO => Database Abstraction Object, helpers to actually perform CRUD 
Model => Schema definition, via SQAlchemy ORM 

for long term maintenance you might use alembic to perform surgical migraions (changes to the schema which preserve data) 
but for now it's not necessary 
our data / schema is fast evoloving so just be prepared to blow away your tables and recreat them as needed 

when you create a model, you will need to add it to init_db.py and then run this script (standalone, i.e. as '__main__' 
sqlalcemy will take care of implementing the schema 