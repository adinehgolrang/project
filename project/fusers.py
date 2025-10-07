import sqlite3
import tkinter
import re

cnt=sqlite3.connect("shop.db")
userId=''

def login(txtUser,txtPass,lblMsg,btnLogin,btnShopPanel,btnAdmin,btnViewCart):
    global userId
    user=txtUser.get()
    pas=txtPass.get()
    if user=='' or pas=='':
        lblMsg.configure(text="Please Fill the Inputs",fg="red")
        return
    query=f'''
            SELECT * FROM users WHERE username="{user}" AND password="{pas}"
           '''
    result=cnt.execute(query)
    data=result.fetchall()
    if len(data)<1:
        lblMsg.configure(text="Wrong Username or Password...",fg="red")
        return
    lblMsg.configure(text="Welcome to Your Account!",fg="green")

#
    if user == "admin":
        btnShopPanel.configure(state="disabled")
        btnAdmin.configure(state="active")

    else:
        btnShopPanel.configure(state="active")
        btnAdmin.configure(state="disabled")
        btnViewCart.configure(state="active")
#
    query=f'''
            SELECT id FROM users WHERE username="{user}"
          '''
    result=cnt.execute(query)
    data=result.fetchall()
    userId=data[0][0]
    txtUser.delete(0,"end")
    txtPass.delete(0,"end")
    btnLogin.configure(state="disabled")
    btnShopPanel.configure(state="active")

def validate(user,pas,cpas,addr):
    if user=='' or pas=='' or cpas=='' or addr=='':
        return False,"Error:Please Fill the Inputs"
    elif pas!=cpas:
        return False,'ERROR: Password and Confirm Mismatch!'
    query=f'''
            Select * From users WHERE username="{user}"
          '''
    result=cnt.execute(query)
    data=result.fetchall()
    if len(data)>0:
        return False,"ERROR:Username Already Exist"

    regular=r"^(?=.*[A-Za-z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$"
    if not re.match(regular,pas):
        return False,"Invalid Password!!"

    return True,''

def signup():
    def register():
        user=txtUser.get()
        pas=txtPass.get()
        cpas=txtcPass.get()
        addr=txtAddr.get()
        result,msg=validate(user,pas,cpas,addr)
        if not result:
            lblMsg.configure(text=msg,fg='red')
            return
        query=f'''
                INSERT INTO users (username,password,address,score)
                VALUES("{user}","{pas}","{addr}",0)
              '''
        cnt.execute(query)
        cnt.commit()
        lblMsg.configure(text='Your data registered successfully!',fg="green")
        txtUser.delete(0,"end")
        txtPass.delete(0,"end")
        txtcPass.delete(0,"end")
        txtAddr.delete(0,"end")
    winSignup=tkinter.Toplevel()
    winSignup.title("Signup Panel")
    winSignup.geometry('300x300')

    lblUser = tkinter.Label(winSignup, text="Username:")
    lblUser.pack()
    txtUser = tkinter.Entry(winSignup, width=30)
    txtUser.pack()

    lblPass = tkinter.Label(winSignup, text="Password:")
    lblPass.pack()
    txtPass = tkinter.Entry(winSignup, width=30)
    txtPass.pack()

    lblcPass = tkinter.Label(winSignup, text="Password Confirm:")
    lblcPass.pack()
    txtcPass = tkinter.Entry(winSignup, width=30)
    txtcPass.pack()

    lblAddr = tkinter.Label(winSignup, text="Address:")
    lblAddr.pack()
    txtAddr = tkinter.Entry(winSignup, width=30)
    txtAddr.pack()


    lblMsg = tkinter.Label(winSignup, text='')
    lblMsg.pack()

    btnRegister=tkinter.Button(winSignup,text="Register",command=register)
    btnRegister.pack()

    winSignup.mainloop()


def shopPanel():
    def add2cart():
        pid=txtId.get()
        pnum=txtNum.get()
        if pid=='' or pnum=='':
            lblMsg3.configure(text='please fill the inputs!',fg="red")
            return
        if (not pid.isdigit()) or (not pnum.isdigit()):
            lblMsg3.configure(text='invalid data!',fg="red")
            return
        query=f'''
                SELECT * FROM products WHERE id={int(pid)}  
              '''
        result=cnt.execute(query)
        data=result.fetchall()
        if len(data)<1:
            lblMsg3.configure(text='invalid id!',fg='red')
            return

        query=f'''
               SELECT * FROM products WHERE id={int(pid)} AND numbers>={int(pnum)}    
             '''
        result = cnt.execute(query)
        data = result.fetchall()
        if len(data) < 1:
            lblMsg3.configure(text='Not Enough Products!', fg='red')
            return
        query=f'''
                INSERT INTO cart (uid,pid,numbers)
                VALUES({userId},{int(pid)},{int(pnum)})
               '''
        cnt.execute(query)
        cnt.commit()
        lblMsg3.configure(text='Saved to Cart!',fg='green')
        txtId.delete(0,'end')
        txtNum.delete(0,'end')

    winShop=tkinter.Toplevel()
    winShop.title("Shop Panel...")
    winShop.geometry('400x300')
    lstbox=tkinter.Listbox(winShop,width=60)
    lstbox.pack()
    products=getProducts()
    for item in products:
        text=f'Id:{item[0]} ** Name:{item[1]} ** Price:{item[2]} ** Numbers:{item[3]} '
        lstbox.insert(0,text)

    lblId=tkinter.Label(winShop,text='Product id: ')
    lblId.pack()
    txtId=tkinter.Entry(winShop)
    txtId.pack()

    lblNum = tkinter.Label(winShop, text='Product Numbers: ')
    lblNum.pack()
    txtNum = tkinter.Entry(winShop)
    txtNum.pack()

    lblMsg3=tkinter.Label(winShop,text='')
    lblMsg3.pack()

    btnShop=tkinter.Button(winShop,text='Add to Cart',command=add2cart)
    btnShop.pack()


    winShop.mainloop()

def getProducts():
    query='''
            SELECT * FROM products
        '''
    result=cnt.execute(query)
    data=result.fetchall()
    return data


def ViewCart():
    if userId == "":
         return

    win_cart = tkinter.Toplevel()
    win_cart.title("Your Cart")
    win_cart.geometry("400x300")

    query = f'''
        SELECT pid, numbers FROM cart WHERE uid={userId}
            '''

    result = cnt.execute(query)
    data = result.fetchall()
    if  not data:
        lblMsg = tkinter.Label(win_cart, text="Your cart is empty!")
        lblMsg.pack()
        return

    for pid, count in data:
        query= f'''
        SELECT pname FROM products WHERE id={pid}
        
                '''



        result = cnt.execute(query)
        product_data = result.fetchone()
        if product_data:
           pname = product_data[0]
           text = f'Pname: {pname}, & Count: {count}'
           tkinter.Label(win_cart, text=text).pack()





    for pid, count in data:
        query = f'SELECT pname, price FROM products WHERE id={pid}'
        result = cnt.execute(query)
        product_data = result.fetchone()
        if product_data:
            pname, price = product_data
            item_total = price * count
            text = f'Product: {pname}, Count: {count}, Total: {item_total}'
            label = tkinter.Label(win_cart, text=text)
            label.pack()


def adminPanel():
        winAdmin = tkinter.Toplevel()
        winAdmin.title("Admin Panel")
        winAdmin.geometry("500x400")


        lstProducts = tkinter.Listbox(winAdmin, width=70)
        lstProducts.pack()


        query = "SELECT * FROM products"
        result = cnt.execute(query)
        for i in result.fetchall():
            lstProducts.insert('end', f'ID:{i[0]} | Name:{i[1]} | Price:{i[2]} | Numbers:{i[3]}')


        lblId = tkinter.Label(winAdmin, text="Product ID:")
        lblId.pack()
        txtId = tkinter.Entry(winAdmin)
        txtId.pack()

        lblNum = tkinter.Label(winAdmin, text="New Numbers (for Update):")
        lblNum.pack()
        txtNum = tkinter.Entry(winAdmin)
        txtNum.pack()

        lblMsg3 = tkinter.Label(winAdmin, text='')
        lblMsg3.pack()


        def update_product():
            textId = txtId.get()
            textNum = txtNum.get()

            if textId == '' or textNum == '':
                lblMsg3.configure(text='please fill the inputs!', fg="red")
                return

            if (not textId.isdigit()) or (not textNum.isdigit()):
                lblMsg3.configure(text='invalid data!', fg="red")
                return


            query = f"SELECT * FROM products WHERE id={int(textId)}"
            result = cnt.execute(query)
            data = result.fetchall()
            if len(data) < 1:
                lblMsg3.configure(text='invalid product id!', fg="red")
                return


            query = f"UPDATE products SET numbers={int(textNum)} WHERE id={int(textId)}"
            cnt.execute(query)
            cnt.commit()

            lblMsg3.configure(
                text="Updated successfully!",fg="green")

            txtId.delete(0, "end")
            txtNum.delete(0, "end")


            lstProducts.delete(0, "end")
            query = "SELECT * FROM products"
            result = cnt.execute(query)
            for i in result.fetchall():
                lstProducts.insert('end', f'ID:{i[0]} | Name:{i[1]} | Price:{i[2]} | Numbers:{i[3]}')


        def delete_product():
            textId = txtId.get()

            if textId == '':
                lblMsg3.configure(text='please fill the product id!', fg="red")
                return

            if not textId.isdigit():
                lblMsg3.configure(text='invalid id!', fg="red")
                return


            query = f"SELECT * FROM products WHERE id={int(textId)}"
            result = cnt.execute(query)
            data = result.fetchall()
            if len(data) < 1:
                lblMsg3.configure(text='product not found!', fg="red")
                return


            query = f"DELETE FROM products WHERE id={int(textId)}"
            cnt.execute(query)
            cnt.commit()

            lblMsg3.configure(
                text="Deleted successfully!",fg="green")

            txtId.delete(0, "end")
            txtNum.delete(0, "end")


            lstProducts.delete(0, "end")
            query = "SELECT * FROM products"
            result = cnt.execute(query)
            for i in result.fetchall():
                lstProducts.insert('end', f'ID:{i[0]} | Name:{i[1]} | Price:{i[2]} | Numbers:{i[3]}')


        if userId == 1:
            btnUpdate = tkinter.Button(winAdmin, text="Change Numbers", command=update_product)
            btnUpdate.pack()

            btnDelete = tkinter.Button(winAdmin, text="Delete Product", command=delete_product)
            btnDelete.pack()

        winAdmin.mainloop()
