package com.froster.app.ui;

import android.view.View;

import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

/**
 * Desde Android 15 (y obligatorio con targetSdk 36) la app se dibuja detrás de la barra de estado
 * y de la de navegación. Sin esto, lo de arriba de la pantalla (insignias, alerta roja) se ve
 * detrás de la hora. Aquí la barra de la app recibe el alto de la barra de estado como relleno
 * (su color la cubre) y el contenido recibe el de la barra de navegación abajo.
 */
final class Bordes {

    private Bordes() { }

    /**
     * @param barra     la AppBarLayout de arriba, o null si la pantalla no tiene barra (login)
     * @param contenido lo que va debajo; conserva su relleno original y se le suma el del sistema
     */
    static void aplicar(View barra, View contenido) {
        final int bIzq = barra != null ? barra.getPaddingLeft() : 0;
        final int bArriba = barra != null ? barra.getPaddingTop() : 0;
        final int bDer = barra != null ? barra.getPaddingRight() : 0;
        final int bAbajo = barra != null ? barra.getPaddingBottom() : 0;
        final int cIzq = contenido.getPaddingLeft();
        final int cArriba = contenido.getPaddingTop();
        final int cDer = contenido.getPaddingRight();
        final int cAbajo = contenido.getPaddingBottom();

        final View raiz = contenido.getRootView().findViewById(android.R.id.content);
        ViewCompat.setOnApplyWindowInsetsListener(raiz, (v, ins) -> {
            Insets s = ins.getInsets(WindowInsetsCompat.Type.systemBars()
                    | WindowInsetsCompat.Type.displayCutout());
            if (barra != null) {
                barra.setPadding(bIzq + s.left, bArriba + s.top, bDer + s.right, bAbajo);
                contenido.setPadding(cIzq + s.left, cArriba, cDer + s.right, cAbajo + s.bottom);
            } else {
                contenido.setPadding(cIzq + s.left, cArriba + s.top, cDer + s.right, cAbajo + s.bottom);
            }
            return WindowInsetsCompat.CONSUMED;
        });
        ViewCompat.requestApplyInsets(raiz);
    }
}
