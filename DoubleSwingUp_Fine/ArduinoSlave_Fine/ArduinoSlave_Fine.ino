// ArduinoSlave_Fine.ino: COPY of ArduinoSlave.ino with optional /8 Timer3 timing (2026-11-30).
// The team's ArduinoSlave.ino is not changed. Differences:
//   - command magnitude 1..65535 = /64 timer as before; bit 16 set (0x10000 + top) = /8 timer (8x finer);
//   - command 0x2FFFF = probe: replies the 4 bytes "TMR8", does not enable or move the motor;
//   - the motor is enabled by the first motion/hold command (not by any 4 bytes), -1 still disables it;
//   - fix: direction/position are shared with the INT3 step ISR, so they are volatile, direction is
//     8-bit (written in one instruction) and position is copied with interrupts off (a step landing
//     between the two byte reads could corrupt the reported count).
// Old Pi scripts (no bit 16, no probe) behave exactly as with ArduinoSlave.ino.
static uint32_t lastPrint = 0;
// static uint32_t TotalTime = 0;

uint16_t lastRaw = 0;
int counter = 0;

//for stepper driving
int32_t pulses = 0;
volatile int8_t direction = 0;   // shared with ISR(INT3_vect): 8-bit so a write is atomic
volatile int16_t position = 0;   // written by ISR(INT3_vect): copy with interrupts off
int16_t positionTrue = 0;
bool awaitingFirstCommand = true;

// Four-byte signed commands: magnitude 1..65535 = /64, bit 16 selects /8.
const int32_t FINE_TIMER_FLAG = 0x10000L;
const int32_t FINE_TIMER_PROBE = 0x2FFFFL;
const uint8_t TIMER3_DIV64 = (1 << CS31) | (1 << CS30);
const uint8_t TIMER3_DIV8 = (1 << CS31);
const uint8_t TIMER3_CLOCK_MASK = (1 << CS32) | (1 << CS31) | (1 << CS30);

//velocity/frequency calculation
float u = 0;
float v = 0;
float f = 0;

float fLast = 0;
float filter = 1250; //max Hz/second
float filter2 = 0;

static uint32_t tlast = 0; //setup variable for time storage

int16_t raw = 0;
int16_t rawlast = 5850;
//5724 up
uint16_t downVal = 12152; //value when straight down
uint16_t correction = downVal - 8192;//value for straight up
float angleInt = 0;
float angleDiff = 0;
float angleLast = 0;
float targetAngle = 0;
float targetAngleCap = 0;
float targetAngleDiff = 0;
float targetAngleLast = 0;
float error = 0;

int32_t message = 65535;
int32_t messageLast = 65535;
int32_t Test = 123456;
//----------------------------------------------------

//function prototypes
void motorInit();
void motorControl(int32_t pulses);
void interruptInit();

void setup() {
  motorInit();
  interruptInit();
  motorControl(65535);

  pinMode(22,INPUT_PULLUP); //limit switch inputs
  pinMode(27,INPUT_PULLUP);
  pinMode(23,INPUT_PULLUP); //Button input

  digitalWrite(9,HIGH); //disable motor  
  
  Serial.begin(115200); 
  while(!Serial){}
}

void loop() {

      //check limit switches
      if(digitalRead(22) == 0 || digitalRead(27) == 0 || digitalRead(23) == 0){ //if limit switch or button is triggered
        digitalWrite(9,HIGH); //disable motor
        TCCR3B = 0x00; //disable timer
        while(1){} //catch program
      }

      messageLast = message; //store last message

      //receive serial data
      if(Serial.available() >= 4){   //if data is availible
        //message = Serial.read();
        Serial.readBytes((char*)&message, 4); //read the data

      
        if (message == FINE_TIMER_PROBE) {
          // A capability query returns four bytes and does not enable the motor.
          Serial.write(reinterpret_cast<const uint8_t *>("TMR8"), 4);
          return;
        }
        if(message == -1){ //if termination message is sent
          TCCR3B = 0x00;
          digitalWrite(9,HIGH); //disable motor
          awaitingFirstCommand = false;
        }
        else{ //otherwise
          if (awaitingFirstCommand) {
            digitalWrite(9,LOW); //enable motor on the first motion or hold command
            awaitingFirstCommand = false;
          }
          motorControl(message); //forward the motor value
        }

        noInterrupts();
        positionTrue = position; //copy position atomically (16-bit read on an 8-bit AVR)
        interrupts();
        
        Serial.write(positionTrue>>8); //send position to the raspberry pi
        Serial.write(positionTrue);
        //Serial.write('\n'); 
      }
      
      
}

void motorInit(){
  TCCR3A = 0x00;
	TCCR3B = 0x00;
	TCNT3H = 0x00;
	TCNT3L = 0x00;
	OCR3A = 0x0000;
	OCR3B = 0x0000;
	TIMSK3 = 0x00;
	TIFR3 = 0x00;

  TCCR3A = (1<<COM3A0); //set toggle on compare match
	TCCR3B = (1<<WGM33) | (1<<WGM32) | TIMER3_DIV64; // CTC, start in legacy /64 mode

  pinMode(9,OUTPUT);
  pinMode(7,OUTPUT);
  pinMode(5,OUTPUT);

  digitalWrite(9,LOW); //set enable high (active low)
  digitalWrite(7,LOW); //set direction high
}

void motorControl(int32_t pulses){
  if (digitalRead(9) == HIGH || pulses == 0 || pulses < -0x1FFFFL || pulses > 0x1FFFFL) {
    return;
  }
  const uint32_t magnitude = pulses > 0 ? pulses : -pulses;
  const uint16_t top = static_cast<uint16_t>(magnitude);
  if (top == 0) {
    return;
  }
  const uint8_t clock = magnitude >= FINE_TIMER_FLAG ? TIMER3_DIV8 : TIMER3_DIV64;
  digitalWrite(7, pulses > 0 ? HIGH : LOW);
  direction = pulses > 0 ? -1 : 1;

  const uint8_t oldClock = TCCR3B & TIMER3_CLOCK_MASK;
  if (oldClock != clock) {
    const uint8_t mode = TCCR3B & ~TIMER3_CLOCK_MASK;
    TCCR3B = mode;
    uint32_t elapsed = TCNT3;
    // Preserve elapsed pulse time when the timer tick changes by a factor of eight.
    elapsed = clock == TIMER3_DIV8 ? elapsed * 8 : elapsed / 8;
    ICR3 = top;
    TCNT3 = elapsed > top ? top - 1 : elapsed;
    TCCR3B = mode | clock;
  } else {
    ICR3 = top;
    if (TCNT3 > top) {
      TCNT3 = top - 1;
    }
  }
}

void interruptInit(){
  EICRA = (1<<ISC31);// | (1<<ISC30); //set interrupt 3 to trigger on falling edge
	EIMSK = (1<<INT3); //enable external interrupt 3

  sei(); //enable interrupt
  // interrupts();
}

ISR(INT3_vect) //interrupt from OC3A
{
  //increment position by direction
  position = position + direction;
}
