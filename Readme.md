--- Problem c : Inventory Stock reservation Systems.


******  ASSUMPTIONS ******
- Available Stock means -> product can still be sold.
  Available stock = Total stock − active (non-expired) reservations.

- Reserved Stock -> stock blocked due to order.
  Has an expiry time (X minutes).
  Reserved stock is NOT sold yet.
  If the reservation expires → it must return to available stock.

- Confirmed Stock -> Stock that is permanently deducted after order confirmation.
  



**** Database Schema ***
     we need two separate tables :
     (1)Products
     (2)Reservations

     #We need separate tables because product stock is long-lived, while reservations are short-lived and time-based. Keeping them separate makes expiry handling, cleanup, and scalability much simpler.


     (1) product table :
     fields are:
     product_id , name , total_stock , created_at

     (2) Reservations table:
     fields are:
     reservation_id , product_id , order_id , quantity_reserved  , expires_at , status -> (ACTIVE, EXPIRED, CONFIRMED)

    # Note ->  
    (1)Available stock = total_stock − sum(quantity_reserved where status = ACTIVE and expires_at > now)
    (2)Before reserving stock, the system validates that the product exists and that sufficient available stock is present after considering active reservations.


******** API FLOW **********

    (1) Validate request =
    - Product exists.
    - Requested quantity > 0.
    - Sufficient available stock after considering active reservations.

    (2) Create reservation =
    - Insert a record in StockReservation.
    - *Set* -> quantity_reserved, expires_at = now + X minutes , status = ACTIVE.

    (3) Return Response =
    - Reservation ID , Expiry time , Success acknowledgement.

********* Logic **********
    Question (1) : How will the system ensure expired reservations do NOT block stock?
    answer ->  Expired reservations should not block stock by either filtering them out while calculating available stock, or marking them as EXPIRED using a background cleanup process.

    Question (2) : When Confirm Order API is called, what things must happen atomically?
    answer > Mark the reservation as CONFIRMED and Deduct the reserved quantity from the product’s total stock.These two operations must happen together to avoid scenarios where stock is deducted without con    firmation or reservations remain active after deduction.


******* Code **********

(1) Project Structure :

    inventory-system/
│
├── app.py
├── db.py
├── requirements.txt
│
├── routes/
│   ├── product_routes.py
│   └── reservation_routes.py
│
└── README.md



(2) app.py :
 - Creates a Flask app and registers routes from product_routes and reservation_routes.
 - Runs the app in debug mode when executed directly.

 (3) db.py
 -  Provides a reusable function to connect to your PostgreSQL database.
 -  A psycopg2 connection object that can be used to execute queries.
 -  Connects to the inventory database on localhost using the provided username and password.

 (3) product_routes.py :
 -  Blueprint setup: product_bp organizes all product-related routes in one module.
 -  Add product (POST /product): Inserts a new product with name and total_stock into the products table. Returns a success message.
 -  Get available stock (GET /stock/<product_id>): Fetches total stock from products. Subtracts the sum of active reservations from stock_reservations. Returns the remaining available stock as JSON.

 (4) reservation_routes.py :
 -   reservation_bp organizes all reservation-related routes.
 -   Reserve stock (POST /reserve): Checks if the requested product exists. Calculates available stock by subtracting active reservations from total stock. If enough stock is available, creates a reservation with status ACTIVE that expires in 10 minutes. Returns a JSON message with the reservation expiry time.
 - Confirm order (POST /confirm):Finds the active reservation for the given order_id that hasn’t expired. Deducts the reserved quantity from the product’s total stock.Marks the reservation as CONFIRMED. Returns a success message.





******** How To Run *******
  1. Clone the repository and navigate to the project folder:
      git clone <repo-url>
      cd Inventory_System
  2. Activate the virtual environment :
     source venv/bin/activate
  3. install dependancies :
     pip install -r requirements.txt
  4. Run the Flask app:
     export FLASK_APP=app.py
     export FLASK_ENV=development
     flask run
  5. server will start   


******** TESTING API **********


(1) RESERVE STOCK :
    curl -X POST http://127.0.0.1:5000/reserve \
    -H "Content-Type: application/json" \
    -d '{"product_id":1, "order_id":"ORD101", "quantity":2}'
  
(2) CONFIRM ORDER :
    curl -X POST http://127.0.0.1:5000/confirm \
    -H "Content-Type: application/json" \
    -d '{"order_id":"ORD101"}'

 (3) CHECK AVAILABLE STOCK :
     curl http://127.0.0.1:5000/stock/1




