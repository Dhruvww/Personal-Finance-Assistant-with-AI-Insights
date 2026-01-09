import csv
import random
from datetime import datetime

# Define parameters
num_months = 12  # Number of months in a year
users = [

    {'id': 6, 'name': 'Arjun', 'income': 189000},
    {'id': 7, 'name': 'Sahil', 'income': 220000},
]

# Mapping of expense names to categories and their value ranges
expense_mapping = {
    'Coffee': (1500, 2000),
    'Taxi': (5000, 6000),
    'Dinner': (2000, 6000),
    'Gym Membership': (1500, 2000),
    'Rent': (7000, 8000),
    'Grocery Shopping': (3000, 4000),
    'Cab Fare': (1000, 1500),
    'Washing Machine Repair': (200, 1000),
    'Tution fees': (5000, 15000),
    'Phone recharge': (1000, 2000)
}

# Generate CSV data
with open('expenses_data2.csv', mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(['date', 'user_id', 'user_name',
                     'income', 'max_expense',
                     'expense_name',
                     'value', 'expense_category'])

    # Set start year
    start_year = 2024

    for user in users:
        for month in range(1, num_months + 1):
            # Generate the date for the first day of the month
            date = datetime(start_year, month, 1)

            # Calculate maximum allowable expense as 70% of income
            max_expense = round(user['income'] * 0.7, 2)

            # Iterate through each expense category
            for expense_name in expense_mapping.keys():
                expense_category = expense_name
                min_value, max_value = expense_mapping[expense_name]

                # Generate a random value within the specified range
                value = random.randint(min_value, max_value)

                # Write row with user's income and max_expense included
                writer.writerow([date.strftime('%Y-%m-%d'), user['id'], user['name'],
                                 user['income'], max_expense,
                                 expense_name,
                                 value, expense_category])

print("Generated monthly expense data for all categories and saved to 'expenses_data2.csv'.")