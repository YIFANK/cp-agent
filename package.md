## Problem Statement

In the mystical land of Computopia, where numbers dance and algorithms sing, there lives a cheerful Busy Beaver named Benny. Benny is not just any beaver; he is a master of numbers and loves to play with them. One day, Benny stumbled upon a magical integer, denoted as \( x \), which is a positive integer written in base \( b \) (where \( 1 \leq b \leq 10^5 \)). Benny was curious to find two positive integers \( y \) and \( z \) such that \( x + y = z \) and both \( y \) and \( z \) have the same multiset of base-\( b \) digits. However, there is a catch: neither \( y \) nor \( z \) can have leading zeroes. Can you help Benny find these integers, or will he be left puzzled? If such integers exist, output them; otherwise, state that they do not exist.

## Input

The input consists of two lines: the first line contains a positive integer \( x \) (with \( 1 \leq x \leq 10^{10^5} \)), and the second line contains a positive integer \( b \) (with \( 1 \leq b \leq 10^5 \)).

## Output

If integers \( y \) and \( z \) exist, output them on a single line separated by a space. If they do not exist, output 'NO'.

## Generator

```cpp
#include "testlib.h"
#include <iostream>
#include <string>
#include <random>

using namespace std;

int main() {
    registerGen();
    int b = rnd.next(1, 100000);
    string x = "";
    int length = rnd.next(1, 100);
    for (int i = 0; i < length; ++i) {
        x += to_string(rnd.next(0, b - 1));
    }
    // Ensure x is a valid positive integer
    x[0] = to_string(rnd.next(1, b - 1))[0];
    cout << x << endl;
    cout << b << endl;
    return 0;
}
```

## Validator

```cpp
#include "testlib.h"
#include <iostream>
#include <string>

using namespace std;

int main(int argc, char *argv[]) {
    registerValidation(argc, argv);
    string x = inf.readString();
    int b = inf.readInt(1, 100000);
    inf.readEol();
    string y = inf.readString();
    string z = inf.readString();
    inf.readEol();
    // Validate x, y, z
    // Check if y and z are valid positive integers
    if (y == "NO" && z == "") {
        return 0;
    }
    // Additional checks can be added here
    return 0;
}
```