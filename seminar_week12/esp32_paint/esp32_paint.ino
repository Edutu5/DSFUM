#include <Adafruit_GFX.h>
#include "Arduino_ST7789.h"
#include <SPI.h>
#define TFT_MOSI 23
#define TFT_SCLK 18
#define TFT_DC   2
#define TFT_RST  4
#define TFT_CS   0
Arduino_ST7789 tft = Arduino_ST7789(TFT_DC, TFT_RST, TFT_MOSI, TFT_SCLK, TFT_CS);

void setup(void)
{
    Serial.setRxBufferSize(8192);
    Serial.begin(115200);
    tft.init(240, 240);
    tft.setRotation(-1);
    tft.fillScreen(WHITE);
}

void loop()
{
    if (Serial.available())
    {
        String line = Serial.readStringUntil('\n');
        int x, y, r;
        unsigned int c;
        if (line.startsWith("C"))
            tft.fillScreen(WHITE);
        else if (sscanf(line.c_str(), "P %d %d %d %u", &x, &y, &r, &c) == 4)
            tft.fillCircle(x, y, r, c);
    }
}
