package sv.zuno.geomovil;

// The web server is private to each owner's GitHub account.
final class Vision {
    static void open(Main screen) {
        screen.button(screen.root,"Iniciar Geo Sleuth web",true,
            () -> screen.link("https://codespaces.new/zunosv/geo-sleuth-android"));
        screen.button(screen.root,"Volver a mi entorno",false,
            () -> screen.link("https://github.com/codespaces"));
    }
}
