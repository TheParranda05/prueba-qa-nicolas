package com.saucelabs.mydemoapp.android.utils;
import com.saucelabs.mydemoapp.android.R;
import com.saucelabs.mydemoapp.android.model.ProductModel;
public final class ProductImages {
    private ProductImages() { }
    public static int forColor(ProductModel product, int color) {
        if ("Sauce Labs Backpack".equals(product.getTitle())) {
            switch (color) {
                case Constants.BLUE: return R.drawable.ic_product4_blue;
                case Constants.GRAY: return R.drawable.ic_product4_gray;
                case Constants.GREEN: return R.drawable.ic_product4_green;
                default: return R.drawable.ic_product4;
            }
        }
        return product.getImageVal();
    }
}
