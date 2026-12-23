"""simulate.py with the faster solver of fast_qr.py for refitted limits. Same options. Written by AI (Claude)."""
import fast_qr, learn, simulate

learn.quantile_regression = fast_qr.quantile_regression
if __name__ == "__main__":
    simulate.main()
