from collections.abc import Callable
from typing import Any
from PIL import Image, ImageFilter

class Color(tuple):

    def __new__(cls, *args):
        # Allow creation via Vector(1, 2, 3) or Vector([1, 2, 3])
        if len(args) == 1 and hasattr(args[0], '__iter__'):
            return super().__new__(cls, args[0])
        return super().__new__(cls, args)

    def __binaryoperation(self, other: 'Color | tuple | int | float', oper: Callable) -> 'Color':
        """
        Generic funciton to handle all element wise operations
        """
        if isinstance(other, (int, float)):
            return Color(oper(a, other) for a in self)
        if isinstance(other, Color) or isinstance(other, tuple):
            if other.__len__() != self.__len__():
                raise ValueError("Vactors must be the same length to do arithmetic")
            return Color(oper(a, b) for a, b in zip(self, other))
        return NotImplemented # Catch all

    def __repr__(self) -> str:
        return super().__repr__()

    def __str__(self) -> str:
        return super().__str__()

    def __add__(self, other: 'Color | tuple | int | float') -> 'Color':
        return self.__binaryoperation(other, lambda a, b: a + b)

    def __sub__(self, other: 'Color | tuple | int | float') -> 'Color':
        return self.__binaryoperation(other, lambda a, b: a - b)

    def __mul__(self, other: 'Color | tuple | int | float') -> 'Color | int | float':
        """
        If other is a Color or tuple then do a dot product
        otherwise, scalar multiplication
        """
        intermit_result = self.__binaryoperation(other, lambda a, b: a * b) 
        if isinstance(other, (Color, tuple)):
            return sum(intermit_result)
        return intermit_result
    
    def __abs__(self) -> float:
        """
        Returns the magnitude of the vector like class
        """
        return (sum(self.pow(2)))**0.5

    def pow(self, exponent: float | int) -> 'Color':
        return Color([x**exponent for x in self])

    def sum(self) -> int:
        return sum(self)
    
    def greyscale(self) -> int:
        return sum(self) // 3

def count_col_color_changes(im: Image.Image, col: int, threshold: int) -> int:
    num_changes = 0
    ref_color = Color(im.getpixel((0, col)))
    for row in range(1, im.size[0]):
        delta = abs( ref_color - Color(im.getpixel((row, col))) )
        if delta > threshold:
            num_changes += 1
            ref_color = Color( im.getpixel((row, col)) )
    # print(num_changes)
    return num_changes

def count_row_color_changes(im: Image.Image, row: int, threshold: int) -> int:
    num_changes = 0
    ref_color = Color(im.getpixel((row, 0)))
    for col in range(1, im.size[1]):
        delta = abs( ref_color - Color(im.getpixel((row, col))) )
        if delta > threshold:
            num_changes += 1
            ref_color = Color( im.getpixel((row, col)) )
    # print(num_changes)
    return num_changes

def generate_edge_image(im: Image.Image, threshold: int = 0) -> Image.Image:
    edge_image = Image.new(im.mode, im.size)
    for row in range(1, im.size[0] - 1):
        for col in range(1, im.size[1] - 1):
            left_pix = Color(im.getpixel((row - 1, col)))
            right_pix = Color(im.getpixel((row + 1, col)))
            down_pix = Color(im.getpixel((row, col + 1)))
            up_pix = Color(im.getpixel((row, col - 1)))

            channel_value = \
                        int(max( abs(left_pix - right_pix), abs(up_pix - down_pix) ))
            if channel_value <= threshold:
                channel_value = 0
            else: 
                channel_value = 255
            edge_image.putpixel((row, col), (channel_value, channel_value, channel_value))
    return edge_image

def main():
    im: Image.Image = Image.open("./stitch_patter.jpeg")
    print(im.size)
    max_num_squares_row = 0
    max_num_squares_col = 0
    for row in range(im.size[0]):
        num_squares = (count_row_color_changes(im, row, 200) / 2)
        if max_num_squares_row < num_squares:
            max_num_squares_row = num_squares
    for col in range(im.size[1]):
        num_squares = (count_col_color_changes(im, col, 200) / 2) 
        if max_num_squares_col < num_squares:
            max_num_squares_col = num_squares
    print(f"{max_num_squares_row}x{max_num_squares_col}")
    # im.show()
    
if __name__ == "__main__":
    main()
