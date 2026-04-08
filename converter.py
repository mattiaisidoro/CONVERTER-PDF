import fitz
from PIL import Image
import io
import os
import json
import glob

def converter(file_path):
    pdf = fitz.open(file_path)
    converted_image= 0

    #creaziono/controllo esistenza cartella immagini e labels
    os.makedirs("dataset/immagini", exist_ok=True)
    os.makedirs("dataset/labels", exist_ok=True)
    #salvo nome pdf senza .pdf per creare corrispettiva immagine
    pdf_name = os.path.splitext(os.path.basename(file_path))[0]

    #prima pagina contiene
    parameters_pag1 = ["VASSOIO", "TIPO FILM", "TIPO PRODOTTO", "CODICE A BARRE", "CONTROLLO LOTTO"]
    #seconda contiene
    parameters_pag2 =["ETICHETTA", "CODICE A BARRE", "VASCHETTA"]
    
    #ciclo for su ogni pagina
    for index in range(len(pdf)):
        page= pdf[index]       
        
        #TESTO
        page_text = page.get_text("text").upper()
        rows = page_text.split('\n') # divido ogni volta che vado a capo
        
        #in relazione alla pagina scelgo criteri
        parameters = parameters_pag1 if index == 0 else parameters_pag2
        extract_data = {}

        for param in parameters:
            result = "NON TROVATO"
            #controllo tutte le righe del pdf
            for i, row in enumerate(rows):
                 if param in row:
                     if i +1 < len(rows): #controllo che non sia ultima riga
                          result = rows[i+1]
                     break
                
            extract_data[param] = result

        print(f"\nCONTROLLO PAGINA {index +1}")

        for k, v in extract_data.items():
                print(f"- {k}: {v}")

    #GESTIONE IMMAGINI     
        
        image_list= page.get_images(full=True)
        # now i have a tuple list with index imag ,xref etc..

        for img_index, img_info in enumerate (image_list):
                xref = img_info[0]
                #here i get the xref

                #estrae un dizionario
                base_image = pdf.extract_image(xref)
                image_bytes= base_image["image"]
                
                immagine = Image.open(io.BytesIO(image_bytes))
                
                if immagine.width > 400 and immagine.height > 400:
                    base_name = f"{pdf_name}_pag{index +1}_{img_index}"

                    #salvo imm nella cartella immagini
                    img_path= os.path.join("dataset", "immagini", f"{base_name}.png")
                    immagine.save(img_path)
                    print(f" -> Salvato: {img_path} (Risoluzione: {immagine.width}x{immagine.height})")
                    converted_image += 1

                    #salvo corrispettiva label nella cartella labels
                    # uso formatp Json (forse meglio txt se YOLO??)
                    json_path = os.path.join("dataset", "labels", f"{base_name}.json")
                    with open(json_path, 'w', encoding= 'utf-8') as f:
                         json.dump(extract_data, f, indent=4, ensure_ascii= False)

    return converted_image

def main():
     
    input_folder = "pdf_da_elaborare" #cartella contenente i pdf 
    
    # Creiamo la cartella di input se non esiste
    os.makedirs(input_folder, exist_ok=True)
    
    #cerchiamo tutti i file .pdf dentro la cartella
    lista_pdf = glob.glob(os.path.join(input_folder, "*.pdf"))
    
    if not lista_pdf:
        print(f"Nessun PDF trovato nella cartella '{input_folder}'.")
       
        return
    
    print(f"Trovati {len(lista_pdf)} PDF.\n")
    
    
    totale_immagini_estratte = 0
    
   #scorro ogni pdf
    for file_pdf in lista_pdf:
        #chiamo la funzione su ogni pdf e sommo il numero di immagini estratte
        immagini_file_corrente = converter(file_pdf)
        totale_immagini_estratte += immagini_file_corrente
       
        
    print(f"\nFINITO! Ho estratto un totale di {totale_immagini_estratte} immagini/labels.")

if __name__ == '__main__':
    main()


""""""