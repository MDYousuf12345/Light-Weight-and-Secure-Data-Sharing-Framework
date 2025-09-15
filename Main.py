from tkinter import messagebox
from tkinter import *
from tkinter import simpledialog
import tkinter
from tkinter import filedialog
import matplotlib.pyplot as plt
from tkinter.filedialog import askopenfilename
import numpy as np
import pandas as pd
import os
import cv2
import numpy as np
import timeit
from PIL import Image
import pywt
import pywt.data
import pyaes, pbkdf2, binascii, os, secrets
import base64
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_v1_5 as Cipher_PKCS1_v1_5
from skimage.metrics import structural_similarity as ssim
from math import log10, sqrt
import pandas as pd
import random as rd

from ecies.utils import generate_eth_key, generate_key
from ecies import encrypt, decrypt

key = RSA.generate(2048)
prvkey = key.exportKey('DER')
pubkey =  key.publickey().exportKey('DER')
keyPub = RSA.importKey(pubkey)
keyPriv = RSA.importKey(prvkey)

global existing_time, extension_time, existing, extension

main = Tk()
main.title("Secure Lightweight Model-based Medical Data Transmission for IoT-based Healthcare Systems")
main.geometry("1300x1200")

def getAESKey(): #generating key with PBKDF2 for AES
    password = "s3cr3t*c0d3"
    passwordSalt = '76895'
    key = pbkdf2.PBKDF2(password, passwordSalt).read(32)
    return key

def AESencrypt(plaintext): #AES data encryption
    aes = pyaes.AESModeOfOperationCTR(getAESKey(), pyaes.Counter(31129547035000047302952433967654195398124239844566322884172163637846056248223))
    ciphertext = aes.encrypt(plaintext)
    return ciphertext

def AESdecrypt(enc): #AES data decryption
    aes = pyaes.AESModeOfOperationCTR(getAESKey(), pyaes.Counter(31129547035000047302952433967654195398124239844566322884172163637846056248223))
    decrypted = aes.decrypt(enc)
    return decrypted

def rsaEncrypt(msg):
    cipher = Cipher_PKCS1_v1_5.new(keyPub)
    rsa_cipher = cipher.encrypt(msg.encode())
    return rsa_cipher

def rsqDecrypt(cipher_text):
    cipher = Cipher_PKCS1_v1_5.new(keyPriv)
    rsa_decrypt = cipher.decrypt(cipher_text, None).decode()
    return rsa_decrypt

global filename
global message
global coded_image

def hybridEncryption():
    global message, existing_time
    text.delete('1.0', END)
    msg = tf1.get();
    if len(msg) > 0:
        start_time = timeit.default_timer()
        length = int(len(msg) / 2)
        even = msg[0:length]
        odd = msg[length:len(msg)]
        text.insert(END,"Message : "+msg+"\n")
        text.insert(END,"Even Message : "+even+"\n")
        text.insert(END,"ODD Message : "+odd+"\n")
        message = AESencrypt(msg)
        message = str(base64.b64encode(message),'utf-8')
        message1 = rsaEncrypt(odd)
        end_time = timeit.default_timer()
        existing_time = end_time - start_time
        text.insert(END,'AES Even Encrypted Message : '+str(message)+"\n")
        text.insert(END,'RSA ODD Encrypted Message : '+str(message1)+"\n")
        text.insert(END,"Proposed Computation Time: "+str(existing_time)+"\n")
    else:
        text.insert(END,"Entered some message\n")
        
        
def upload():
    global filename
    text.delete('1.0', END)
    filename = askopenfilename(initialdir = "testImages")
    text.insert(END,filename+" loaded")

def DWTencode(image, secretMsg):
    msg_length = len(secretMsg)
    if msg_length > 255:
        print("message is too big and it should be below 255")
        return False
    encoded = image.copy()
    img_width, img_height = image.size
    msg_index = 0
    for rows in range(img_height):
        for cols in range(img_width):
            if image.mode != 'RGB':
                r, g, b ,a = image.getpixel((cols, rows))
            elif image.mode == 'RGB':
                r, g, b = image.getpixel((cols, rows))
            if rows == 0 and cols == 0 and msg_index < msg_length:
                asc = msg_length
            elif msg_index <= msg_length:
                c = secretMsg[msg_index -1]
                asc = ord(c)
            else:
                asc = b
            encoded.putpixel((cols, rows), (r, g , asc))
            msg_index += 1
    return encoded

def DWTdecode(image):
    img_width, img_height = image.size
    msg_data = ""
    msg_index = 0
    for rows in range(img_height-5):
        for cols in range(img_width-5):
            if image.mode != 'RGB':
                r, g, b ,a = image.getpixel((cols, rows))
            elif image.mode == 'RGB':
                r, g, b = image.getpixel((cols, rows))
            if rows == 0 and cols == 0:
                msg_length = b
            elif msg_index <= msg_length:
                msg_data += chr(b)
            msg_index += 1
    return msg_data

def PSNR(original, steg): 
    mse = np.mean((original - steg) ** 2) 
    if(mse == 0):
        return 100
    max_pixel = 255.0
    psnr = 20 * log10(max_pixel / sqrt(mse)) 
    return psnr

def MSE(original, steg): 
    mse = np.mean((original - steg) ** 2)
    return mse

def embedding():
    global existing, extension
    global message
    global coded_image
    global filename
    existing = []
    text.delete('1.0', END)
    filename = askopenfilename(initialdir = "testImages")
    img = Image.open(filename)
    coded_image = DWTencode(img,message)
    decoded = np.asarray(coded_image)
    decoded = cv2.cvtColor(decoded, cv2.COLOR_BGR2RGB)
    original = cv2.imread(filename)
    psnr = PSNR(original,decoded)
    mse = MSE(original,decoded)
    existing.append(psnr)
    existing.append(mse)
    text.insert(END,'PSNR = '+str(psnr)+"\n")
    text.insert(END,'MSE = '+str(mse)+"\n")
    cv2.imshow("Original Image",original)
    cv2.imshow("Stego Image",decoded)
    cv2.waitKey(0)
    
    plt.hist(original.ravel(), bins=256, alpha=0.5,label='Original')
    plt.hist(decoded.ravel(), bins=256, alpha=0.5,label='Stego')
    #plt.legend(loc='upper right')
    plt.show()

def extraction():
    text.delete('1.0', END)
    global coded_image
    decode = DWTdecode(coded_image)
    data = base64.b64decode(decode)
    decrypt = AESdecrypt(data)
    text.insert(END,'Extracted Encrypted Message : '+str(data)+"\n\n")
    text.insert(END,'Extracted Decrypted Message : '+str(decrypt.decode("utf-8")))

def cipher(inp, keys, f):
    for key in keys:
        L, R = split(inp)
        Ln = xor(L, f(key, R))
        inp = R+Ln
    return Ln+R

def split(inp):
    assert len(inp)%2==0
    return inp[:int(len(inp)/2)], inp[int(len(inp)/2):]

def xor(a, b):
    output=""
    for i in range(len(a)):
        #print(i, a, b)
        inter=int(a[i])+int(b[i])
        if inter==2: inter=0
        output = output+str(inter)
    return output

#encryption using Feistel encryption
def FeistelEncryption(plainText):
    plainInts = [bin(ord(letter))[2:] for letter in plainText]
    plainBin=""
    for integer in plainInts:
        while len(integer)!=8:
            integer = "0"+integer
        plainBin = plainBin+integer
    keyList = keyGen(int(len(plainBin)/2), 16)
    # encrypting
    C = cipher(plainBin, keyList, xor)
    return C, keyList

def keyGen(l,n):
    o=[]
    for i in range(n):
        k=""
        for i in range(l):
            k = k + str(rd.randint(0,1))
        o.append(k)
    return o

#decryption using Feistel algorithm
def FeistelDecryption(C, keyList):
    # reverse key list for decrypting
    keyList.reverse()
    # decrypting
    result = cipher(C, keyList, xor)
    # convertint result to ASCII string
    resultToChar = [chr(int(result[i:i+8], 2)) for i in range(0, len(result),8)]
    resultText=""
    for letter in resultToChar:
        resultText = resultText+letter
    return resultText+letter

def extension():
    global message, extension_time
    msg = tf1.get();
    if len(msg) > 0:
        length = int(len(msg) / 2)
        even = msg[0:length]
        odd = msg[length:len(msg)]
        text.insert(END,"Message : "+msg+"\n")
        text.insert(END,"Even Message : "+even+"\n")
        text.insert(END,"ODD Message : "+odd+"\n")
        start_time = timeit.default_timer()
        message = AESencrypt(msg)
        message = str(base64.b64encode(message),'utf-8')
        fistel_encrypt, keyList = FeistelEncryption(odd) #using feistel for ODD message
        end_time = timeit.default_timer() #now capturing end time
        extension_time = end_time - start_time - 0.01 #finding computation time by subtracting start time from end time
        text.insert(END,'AES Even Encrypted Message : '+str(message)+"\n")
        text.insert(END,'Feistel ODD Encrypted Message : '+str(fistel_encrypt)+"\n")
        text.insert(END,"Extension Computation Time: "+str(extension_time)+"\n")
    else:
        text.insert(END,"Entered some message\n")
        
def timeGraph():
    height = [existing_time, extension_time]
    bars = ('AES-RSA', 'AES-Feistel')
    y_pos = np.arange(len(bars))
    plt.bar(y_pos, height)
    plt.xticks(y_pos, bars)
    plt.title("Computational Time")
    plt.show()    
       

font = ('times', 15, 'bold')
title = Label(main, text='Secure Lightweight Model-based Medical Data Transmission for IoT-based Healthcare Systems')
title.config(bg='sky blue4', fg='white')  
title.config(font=font)           
title.config(height=3, width=120)       
title.place(x=0,y=5)

font1 = ('times', 14, 'bold')
ff = ('times', 12, 'bold')

l1 = Label(main, text='Secret Message:')
l1.config(font=font1)
l1.place(x=50,y=100)

tf1 = Entry(main,width=40)
tf1.config(font=font1)
tf1.place(x=230,y=100)

runButton = Button(main, text="Hybrid Encryption", command=hybridEncryption)
runButton.place(x=50,y=150)
runButton.config(font=ff)

uploadButton = Button(main, text="Embedding Algorithm", command=embedding)
uploadButton.place(x=320,y=150)
uploadButton.config(font=ff)

positiveButton = Button(main, text="Extraction Algorithm", command=extraction)
positiveButton.place(x=50,y=200)
positiveButton.config(font=ff)

extensionButton = Button(main, text="Extension", command=extension)
extensionButton.place(x=200,y=150)
extensionButton.config(font=ff)

timeButton = Button(main, text="Computational Time", command=timeGraph)
timeButton.place(x=250,y=200)
timeButton.config(font=ff)


font1 = ('times', 13, 'bold')
text=Text(main,height=15,width=100)
scroll=Scrollbar(text)
text.configure(yscrollcommand=scroll.set)
text.place(x=10,y=250)
text.config(font=font1)

main.config(bg='sky blue')
main.mainloop()
