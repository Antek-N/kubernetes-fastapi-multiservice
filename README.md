# Projekt Zaliczeniowy: Kontenerowa Aplikacja Wielousługowa w Kubernetes

Prosta aplikacja mikrousługowa napisana w Pythonie (FastAPI), zaimplementowana i uruchomiona w lokalnym klastrze Kubernetes (Minikube).

## 🏗️ Architektura Systemu

Projekt składa się z 3 niezależnych usług komunikujących się synchronicznie przez HTTP REST:

1. **Frontend (Bramka API):** Odbiera żądania zewnętrzne od użytkownika i przekazuje je do warstwy procesora.
2. **Processor (Warstwa Logiczna):** Przetwarza dane (zamiana tekstu na wielkie litery). Usługa jest **skalowana (2 repliki)**, a ruch między nimi jest automatycznie balansowany przez Kubernetes Service.
3. **Storage (Warstwa Danych):** Odbiera przetworzone dane i zapisuje je trwale w pliku tekstowym przy użyciu wolumenu typu `hostPath`.

---

# Instrukcja Uruchomienia

Wszystkie polecenia należy wykonywać w głównym katalogu projektu.

## Uruchomienie środowiska i przełączenie Dockera

### Uruchomienie klastra

```bash
minikube start
```

### Skierowanie Dockera na rejestr Minikube

#### Windows (PowerShell)

```powershell
minikube docker-env | Invoke-Expression
```

#### Linux / macOS (Terminal)

```bash
eval $(minikube docker-env)
```

#### Windows (Klasyczny CMD)

```cmd
@FOR /f "tokens=*" %i IN ('minikube -p minikube docker-env') DO @%i
```

## Budowanie obrazów kontenerów

```bash
docker build -t frontend-app:latest ./frontend
docker build -t processor-app:latest ./processor
docker build -t storage-app:latest ./storage
```

## Uruchomienie aplikacji w Kubernetes

```bash
kubectl apply -f k8s/
```

## Dostęp do aplikacji (Tunelowanie)

Aby uzyskać dostęp do usługi Frontend, należy otworzyć tunel sieciowy (nie zamykaj tego okna terminala):

```bash
minikube service frontend-service
```

Aplikacja będzie dostępna pod wygenerowanym adresem lokalnym (np. `http://127.0.0.1:59975`).

---

# Przykład działania i weryfikacja

W celu sprawdzenia pełnego przepływu danych w aplikacji należy wykonać poniższe kroki w nowym oknie terminala (bez zamykania aktywnego tunelu `minikube service`).

## Wywołanie żądania (Wysłanie danych)

Wpisać w programie PowerShell poniższe polecenie (port należy dostosować do wartości wygenerowanej przez Minikube):

```powershell
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:59975/submit?text=test_dzialania"
```

### Oczekiwany wynik w terminalu

Aplikacja zwraca obiekt JSON potwierdzający przetworzenie danych oraz ich poprawny zapis:

```json
{
  "status": "Processed",
  "processor_pod": "processor-deployment-85d5d994cb-vtxnk",
  "storage_response": {
    "status": "Success",
    "entry": "Processor: processor-deployment-85d5d994cb-vtxnk | Data: TEST_DZIALANIA"
  }
}
```

## Sprawdzenie logów (Weryfikacja Load Balancingu)

Weryfikacja logów podu procesora, który przetworzył żądanie (nazwa podu jest widoczna w polu `processor_pod` w otrzymanej odpowiedzi):

```bash
kubectl logs processor-deployment-85d5d994cb-vtxnk
```

W logach widoczna będzie linia potwierdzająca operację:

```text
[processor-deployment-85d5d994cb-vtxnk] Processing: test_dzialania -> TEST_DZIALANIA
```

## Sprawdzenie zapisu na wolumenie (Storage)

Użycie polecenia `exec` pozwala upewnić się, że dane zostały trwale zapisane w pliku `results.txt` wewnątrz podu storage.

### Pobranie dokładnej nazwy podu

```bash
kubectl get pods
```

### Odczyt zawartości pliku

```bash
kubectl exec -it <NAZWA_PODU_STORAGE> -- cat /app/data/results.txt
```

W wyniku wykonania polecenia widoczna będzie zapisana linia:

```text
Processor: processor-deployment-85d5d994cb-vtxnk | Data: TEST_DZIALANIA
```

---

# Testowanie skalowania usługi (Dynamiczne skalowanie)

W celu weryfikacji mechanizmu skalowania klastra na żywo, można zmienić liczbę replik warstwy logicznej (`processor`) bezpośrednio z poziomu konsoli bez przerywania działania aplikacji.

### Zwiększenie liczby replik usługi

Uruchom poniższe polecenie w oknie terminala, aby zwiększyć liczbę działających instancji procesora z 2 do 3:

```bash
kubectl scale deployment processor-deployment --replicas=3
```

### Weryfikacja stanu klastra

Natychmiast po wysłaniu żądania przeskalowania, pobierz aktualną listę podów:

```bash
kubectl get pods
```

### Oczekiwany wynik w terminalu

W wyniku wykonania polecenia na liście pojawi się nowy, trzeci pod usługi procesora, który w pierwszej sekundzie przejdzie w status `ContainerCreating`, a chwilę później w `Running`:

```text
NAME                                    READY   STATUS              RESTARTS   AGE
frontend-deployment-55d5dc77b8-zdzwl    1/1     Running             0          5m
processor-deployment-6fd4fdd7b-5zlzl    1/1     Running             0          5m
processor-deployment-6fd4fdd7b-zr8kl    1/1     Running             0          5m
processor-deployment-6fd4fdd7b-x987y    0/1     ContainerCreating   0          2s
storage-deployment-6d4549486c-wsvtl     1/1     Running             0          5m
```