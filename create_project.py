from pathlib import Path

#current working directory
root =Path(".")

#Folder to create

folders=[
    "app/api",
    "app/core",
    "app/rag",
    "app/services",
    "data",
    "templates",
    "static",
    "uploads",
    "tests"
]

#Files to create

files=[
    "app/main.py",
    "run.py",
    ".env",
    "ingest_sample_knb.py",
]


#Create folders

for folder in folders:
    (root/folder).mkdir(parents=True, exist_ok=True)

#Create files
for file in files:
    (root/file).touch(exist_ok=True)


print("Project structure created successfully.")
