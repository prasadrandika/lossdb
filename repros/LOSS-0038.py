"""A left join sets the foreign key to None when the other row is missing

package: peewee
"""

from peewee import *
db = SqliteDatabase(':memory:')
class P(Model):
    class Meta: database = db
class C(Model):
    p = ForeignKeyField(P, null=True)
    class Meta: database = db
db.create_tables([P, C])
C.insert({C.p: 99}).execute()
row = C.select(C, P).join(P, JOIN.LEFT_OUTER).get()
row.save()
lost = C.select(C.p).tuples().get()[0] != 99
