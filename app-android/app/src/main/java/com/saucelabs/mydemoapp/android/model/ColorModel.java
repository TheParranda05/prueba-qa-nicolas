package com.saucelabs.mydemoapp.android.model;
import com.saucelabs.mydemoapp.android.R;
import com.saucelabs.mydemoapp.android.utils.Constants;
public class ColorModel {
    private int colorImg;
    private int colorValue;
    public ColorModel(int colorImg, int colorValue) {
        this.colorValue = colorValue;
        this.colorImg = circleFor(colorValue);
    }
    public int getColorImg() { return circleFor(colorValue); }
    public void setColorImg(int value) { colorImg = value; }
    public int getColorValue() { return colorValue; }
    public void setColorValue(int value) { colorValue = value; }
    public static int circleFor(int value) {
        switch(value) {
            case Constants.BLACK: return R.drawable.qa_black_circle;
            case Constants.BLUE: return R.drawable.qa_blue_circle;
            case Constants.GRAY: return R.drawable.qa_gray_circle;
            case Constants.GREEN: return R.drawable.qa_green_circle;
            case Constants.RED: return R.drawable.qa_red_circle;
            case Constants.YELLOW: return R.drawable.qa_yellow_circle;
            case Constants.PINK: return R.drawable.qa_pink_circle;
            case Constants.VIOLET: return R.drawable.qa_violet_circle;
            case Constants.BROWN: return R.drawable.qa_brown_circle;
            case Constants.ORANGE: return R.drawable.qa_orange_circle;
            default: return R.drawable.qa_black_circle;
        }
    }
    public String getName() {
        switch(colorValue) {
            case Constants.BLACK: return "Black";
            case Constants.BLUE: return "Blue";
            case Constants.GRAY: return "Gray";
            case Constants.GREEN: return "Green";
            case Constants.RED: return "Red";
            case Constants.YELLOW: return "Yellow";
            case Constants.PINK: return "Pink";
            case Constants.VIOLET: return "Violet";
            case Constants.BROWN: return "Brown";
            case Constants.ORANGE: return "Orange";
            default: return "Unknown";
        }
    }
    public int getOutline() {
        switch(colorValue) {
            case Constants.BLACK: return R.drawable.qa_black_circle_side;
            case Constants.BLUE: return R.drawable.qa_blue_circle_side;
            case Constants.GRAY: return R.drawable.qa_gray_circle_side;
            case Constants.GREEN: return R.drawable.qa_green_circle_side;
            case Constants.RED: return R.drawable.qa_red_circle_side;
            case Constants.YELLOW: return R.drawable.qa_yellow_circle_side;
            case Constants.PINK: return R.drawable.qa_pink_circle_side;
            case Constants.VIOLET: return R.drawable.qa_violet_circle_side;
            case Constants.BROWN: return R.drawable.qa_brown_circle_side;
            case Constants.ORANGE: return R.drawable.qa_orange_circle_side;
            default: return R.drawable.qa_black_circle_side;
        }
    }
}
