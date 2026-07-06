import pandas as pd
import os

AUTH_FILE = 'data/users.csv'

def initialize_auth():
    os.makedirs('data', exist_ok=True)
    if not os.path.exists(AUTH_FILE):
        df = pd.DataFrame(columns=['Username', 'Password', 'FarmName'])
        df.to_csv(AUTH_FILE, index=False)

def sign_up(username, password, farm_name):
    initialize_auth()
    df = pd.read_csv(AUTH_FILE)
    if username in df['Username'].values:
        return False, "Username already exists!"
    
    new_user = pd.DataFrame([{'Username': username, 'Password': password, 'FarmName': farm_name}])
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(AUTH_FILE, index=False)
    return True, "Registration successful!"

def login(username, password):
    initialize_auth()
    df = pd.read_csv(AUTH_FILE)
    user_row = df[(df['Username'] == username) & (df['Password'] == password)]
    
    if not user_row.empty:
        return True, user_row.iloc[0]['FarmName']
    return False, "Invalid Credentials"
