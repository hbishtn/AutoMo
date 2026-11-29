def is_leap_year(year: int) -> bool:
    """
    Return True if the given year is a leap year, else False.
    """
    if year % 4 != 0:
        return False
    if year % 100 != 0:
        return True
    return year % 400 == 0

# Example usage
if __name__ == "__main__":
    for yr in [1900, 2000, 2004, 2001]:
        print(f"{yr}: {'Leap' if is_leap_year(yr) else 'Common'}")