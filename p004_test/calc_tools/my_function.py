
def add(a,b):
    return a + b

def area(r):
    result_area = 3.14*r**2
    return result_area

if __name__ == '__main__':
    a0 = 3
    b0 = 4
    r0 = 5
    add_result = add(a0,b0)
    area_result = area(r0)
    print(f"{a0}+{b0}={add_result},半径为{r0}圆的面积是:{area_result}")