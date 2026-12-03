#Creating and Writing Text Files
file = open("students.txt", "w", encoding="utf-8")

file.write("Maria Santos\n")
file.write("John Cruz\n")
file.write("Anna Reyes\n")

file.close()

print("Student records saved successfully!")

# #Read an Existing Text File
with open("students.txt", "r", encoding="utf-8") as file:
    content = file.read()

print("STUDENT RECORDS")
print(content)

# # #Read a Text File Line by Line
with open("students.txt", "r", encoding="utf-8") as file:

    for student in file:
        print("Student Name:", student.strip())

#Append New Data to an Existing Text File
with open("students.txt", "a", encoding="utf-8") as file:
    file.write("Carlos Mendoza\n")

print("New student added successfully!")

# #Accepting User Input and Saving to a Text File
print("=== STUDENT REGISTRATION ===")
name = input("Enter student name: ")
program = input("Enter program: ")
year = input("Enter year level: ")

with open("students_info.txt", "a", encoding="utf-8") as file:
    file.write(f"{name},{program},{year}\n")

print("Student information saved!")

#Creating and Writing List to a Text File
students = []

with open("students.txt", "r", encoding="utf-8") as file:

    for line in file:
        students.append(line.strip())

print("Student List:", students)
print("Total Students:", len(students))

#Creating and Writing Dictionary to a Text File
products = {
    "P001": {"name": "Rice", "price": 50, "quantity": 100},
    "P002": {"name": "Sugar", "price": 80, "quantity": 50},
    "P003": {"name": "Coffee", "price": 120, "quantity": 30}
}

with open("inventory.txt", "w", encoding="utf-8") as file:

    for code, product in products.items():

        file.write(
            f"{code},"
            f"{product['name']},"
            f"{product['price']},"
            f"{product['quantity']}\n"
        )

print("Inventory records saved successfully!")

# #Reading and Displaying Dictionary from a Text File
inventory = {}

with open("inventory.txt", "r", encoding="utf-8") as file:

    for line in file:

        code, name, price, quantity = line.strip().split(",")

        inventory[code] = {
            "name": name,
            "price": float(price),
            "quantity": int(quantity)
        }

print("=== INVENTORY RECORDS ===")

for code, product in inventory.items():

    print("Product Code:", code)
    print("Product Name:", product["name"])
    print("Price:", product["price"])
    print("Quantity:", product["quantity"])
    print()

# #Updating Existing Records in a Text File
inventory = {}

# STEP 1: Read existing records
with open("inventory.txt", "r", encoding="utf-8") as file:

    for line in file:

        code, name, price, quantity = line.strip().split(",")

        inventory[code] = {
            "name": name,
            "price": float(price),
            "quantity": int(quantity)
        }

# STEP 2: Update product quantity
product_code = "P001"

if product_code in inventory:

    inventory[product_code]["quantity"] = 75

    # STEP 3: Save updated records
    with open("inventory.txt", "w", encoding="utf-8") as file:

        for code, product in inventory.items():

            file.write(
                f"{code},"
                f"{product['name']},"
                f"{product['price']},"
                f"{product['quantity']}\n"
            )

    print("Product quantity updated successfully!")

else:
    print("Product not found.")