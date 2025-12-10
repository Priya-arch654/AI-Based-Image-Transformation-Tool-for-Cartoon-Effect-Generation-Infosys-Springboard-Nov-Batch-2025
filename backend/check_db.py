from app import app, db, User 
with app.app_context(): 
    print("?? DATABASE USERS:") 
    print("="*40) 
    for u in User.query.all(): 
        print(f"ID:{u.id} | {u.username:<20} | {u.password}") 
    print(f"Total: {User.query.count()} users") 
