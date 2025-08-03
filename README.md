# Bank Application in Python

This is a command-line bank management system that supports:

- Credit, Debit, and Hybrid account types  
- Multiple accounts per customer  
- Persistent storage using Python's `pickle` module  
- Interactive command-line interface (CLI) menu

## Prerequisites

- Python 3.x installed on your system

## How to Run

Run the program using Python 3:

```bash
python bank_app.py


Usage
When prompted, enter menu to start the interactive CLI

Enter test to run predefined test cases that demonstrate core functionality

Data Storage
Customer and account data are saved in the bank_data.pkl file located in the same directory

Data is loaded automatically on program start and saved after every change

Account Types
Credit Account: Allows overdraft (balance can go negative)

Debit Account: Standard account with only available balance for transactions

Hybrid Account: Combines debit balance and a credit limit (like a credit line with a debit account)

Features
Create new customers

Add multiple accounts of different types to customers

Credit (deposit) and debit (withdraw) money from accounts

Check account balances

Search customers by customer number

Search accounts by account number