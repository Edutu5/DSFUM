#include <LiquidCrystal.h>

LiquidCrystal lcd(8, 9, 4, 5, 6, 7);

const byte N = 4;
const char* nume[N] = {"Paine", "Lapte", "Oua", "Apa"};
int pret[N] = {3, 5, 12, 2};
int stoc[N] = {10, 8, 6, 20};
int cantCos[N];
byte sel = 0;
int ultim = -1;

void setup() {
  lcd.begin(16, 2);
  Serial.begin(9600);
  afiseaza();
}

void loop() {
  int b = buton();
  if (b != ultim) {
    ultim = b;
    if (b == 1) sel = (sel + N - 1) % N;
    if (b == 2) sel = (sel + 1) % N;
    if (b == 0 && cantCos[sel] < stoc[sel]) cantCos[sel]++;
    if (b == 3 && cantCos[sel] > 0) cantCos[sel]--;
    if (b == 4) bon();
    afiseaza();
    delay(50);
  }
}

int buton() {
  int v = analogRead(A0);
  if (v < 50) return 0;
  if (v < 195) return 1;
  if (v < 380) return 2;
  if (v < 555) return 3;
  if (v < 790) return 4;
  return -1;
}

void afiseaza() {
  lcd.clear();
  lcd.print(nume[sel]);
  lcd.print(" ");
  lcd.print(pret[sel]);
  lcd.print(" lei");
  lcd.setCursor(0, 1);
  lcd.print("Cos:");
  lcd.print(cantCos[sel]);
  lcd.print(" Stoc:");
  lcd.print(stoc[sel] - cantCos[sel]);
}

void bon() {
  int total = 0;
  for (byte i = 0; i < N; i++) total += cantCos[i] * pret[i];

  if (total == 0) {
    lcd.clear();
    lcd.print("Cos gol");
    delay(1000);
    return;
  }

  Serial.println("START");
  for (byte i = 0; i < N; i++) {
    if (cantCos[i] > 0) {
      Serial.print("ITEM;");
      Serial.print(nume[i]);
      Serial.print(";");
      Serial.print(cantCos[i]);
      Serial.print(";");
      Serial.println(pret[i]);
      stoc[i] -= cantCos[i];
      cantCos[i] = 0;
    }
  }
  Serial.print("TOTAL;");
  Serial.println(total);
  for (byte i = 0; i < N; i++) {
    Serial.print("STOC;");
    Serial.print(nume[i]);
    Serial.print(";");
    Serial.println(stoc[i]);
  }
  Serial.println("END");

  lcd.clear();
  lcd.print("Bon emis");
  lcd.setCursor(0, 1);
  lcd.print("Total: ");
  lcd.print(total);
  lcd.print(" lei");
  delay(1500);
}