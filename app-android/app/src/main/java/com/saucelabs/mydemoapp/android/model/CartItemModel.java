package com.saucelabs.mydemoapp.android.model;

public class CartItemModel {
    private ProductModel productModel;
    private int numberOfProduct;
    private int color;
    private int productImage;
    private String colorName;
    public int getProductImage() { return productImage == 0 ? productModel.getImageVal() : productImage; }
    public void setProductImage(int value) { productImage = value; }
    public String getColorName() { return colorName == null ? "" : colorName; }
    public void setColorName(String value) { colorName = value; }

    public ProductModel getProductModel() {
        return productModel;
    }

    public void setProductModel(ProductModel productModel) {
        this.productModel = productModel;
    }

    public int getNumberOfProduct() {
        return numberOfProduct;
    }

    public void setNumberOfProduct(int numberOfProduct) {
        this.numberOfProduct = numberOfProduct;
    }

    public int getColor() {
        return color;
    }

    public void setColor(int color) {
        this.color = color;
    }
}
