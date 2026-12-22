from database import *
from models import File
import uuid
from uuid import uuid4


db_gen = get_db_conn()

conn = next(db_gen)

print("connection established!")

first_file_id = str(uuid.uuid4())

file = File(id=first_file_id, filename="file_one", status="pending")

if init_db(conn) is None:
    print("database initialized!")

if insert_job(conn, file) is None:
    print("job inserted")

job = get_job(conn, first_file_id)

print("job retrieved: ",job)

next(db_gen, None)
print("first connection closed!")

db_gen_two = get_db_conn()
conn2 = next(db_gen_two)
print("second connection opened")


first_job_new_conn = get_job(conn2, first_file_id)

print("first job inserted with the new conn2: ",first_job_new_conn)

non_inserted_id = str(uuid.uuid4())

non_existent_job = get_job(conn2, non_inserted_id)

print("non existent job (should be None): ", non_existent_job)

try:
    insert_job(conn2, file)
except sqlite3.IntegrityError as err:
    print(err)

second_file_id = str(uuid.uuid4())

file_two = File(id=second_file_id, filename="file_one", status="pending")

if insert_job(conn2, file_two) is None:
    print("file two inserted successfully: ", get_job(conn2, second_file_id))

next(db_gen_two, None)