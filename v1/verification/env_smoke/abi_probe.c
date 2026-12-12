/* Volatile inputs preserve target instructions even with optimization. */
volatile int dividend = -40;
volatile int divisor = 5;
volatile float left = 1.5f;
volatile float right = 2.0f;

int quotient(void) { return dividend / divisor; }
float add_single(void) { return left + right; }
