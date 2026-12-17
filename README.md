# Divisor Sum

Fast exact sigma for up to 128 integers below 2^62: small-prime trial
division, deterministic Miller-Rabin for 64-bit integers, and Brent's
Pollard rho with restarts. Run: `python3 -P -s main.py` reading
`MAKEFUN_INPUT_DIR` (default `/input`) and writing `MAKEFUN_OUTPUT_DIR`
(default `/output`).
