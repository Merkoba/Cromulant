{
  description = "Cromulant - Python+Qt application";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = {self, nixpkgs}:
    let
      supportedSystems = ["x86_64-linux" "aarch64-linux"];
      forAllSystems = nixpkgs.lib.genAttrs supportedSystems;
      manifest = builtins.fromJSON (builtins.readFile ./cromulant/manifest.json);

      mkWonderwords = pythonPackages:
        pythonPackages.buildPythonPackage rec {
          pname = "wonderwords";
          version = "3.0.1";
          pyproject = true;

          src = pythonPackages.fetchPypi {
            inherit pname version;
            sha256 = "5ee43ab6f13823a857a7c3d58c7b4db6a1350bd3aa5f914ed379ad49042a1c36";
          };

          build-system = with pythonPackages; [
            setuptools
            setuptools-scm
          ];

          env.SETUPTOOLS_SCM_PRETEND_VERSION = version;
          doCheck = false;
        };
    in
    {
      packages = forAllSystems (system:
        let
          pkgs = import nixpkgs {inherit system;};
          pythonPackages = pkgs.python3Packages;
          wonderwords = mkWonderwords pythonPackages;
        in
        {
          default = pythonPackages.buildPythonApplication rec {
            pname = manifest.program;
            version = manifest.version;

            src = ./.;

            format = "setuptools";

            nativeBuildInputs = with pkgs; [
              qt6.wrapQtAppsHook
              copyDesktopItems
            ];

            buildInputs = with pkgs; [
              qt6.qtbase
              qt6.qtwayland
            ];

            propagatedBuildInputs = with pythonPackages; [
              pyside6
              platformdirs
              fonttools
              wonderwords
            ];

            # Python apps are wrapped by the Python wrapper; merge the Qt
            # wrapper args into it instead of double-wrapping.
            dontWrapQtApps = true;

            preFixup = ''
              makeWrapperArgs+=(
                "''${qtWrapperArgs[@]}"
                --prefix LD_LIBRARY_PATH : "${pkgs.lib.makeLibraryPath (with pkgs; [
                  libxcb-cursor
                  pipewire
                ])}"
              )
            '';

            postPatch = ''
              # Remove the invocation of _post_install() at the bottom of the file
              # The function definition is left intact but harmless
              sed -i 's/^_post_install()//g' setup.py
            '';

            desktopItems = [
              (pkgs.makeDesktopItem {
                name = manifest.program;
                exec = manifest.program;
                icon = manifest.program;
                desktopName = manifest.title;
                terminal = false;
                categories = ["Utility"];
              })
            ];

            postInstall = ''
              install -Dm644 ${manifest.program}/img/icon.jpg $out/share/icons/hicolor/256x256/apps/${manifest.program}.jpg
            '';
          };
        });

      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs {inherit system;};
          pythonPackages = pkgs.python3Packages;
          wonderwords = mkWonderwords pythonPackages;

          runtimeLibs = with pkgs; [
            qt6.qtbase
            qt6.qtwayland
            libxcb-cursor
            libxcb-util
            libxcb
            libx11
            libxcb-wm
            libxcb-image
            libxcb-keysyms
            libxcb-render-util
            libxkbcommon
            libGL
            pipewire
            glib
            zlib
            fontconfig
            freetype
            dbus
          ];
        in
        {
          default = pkgs.mkShell {
            packages = with pkgs; [
              (pythonPackages.python.withPackages (ps: with ps; [
                gitpython
                pyside6
                platformdirs
                fonttools
                wonderwords
              ]))
              ruff
              mypy
              pyright
            ];

            buildInputs = runtimeLibs;

            shellHook = ''
              export LD_LIBRARY_PATH="${pkgs.lib.makeLibraryPath runtimeLibs}:$LD_LIBRARY_PATH"
              export QT_PLUGIN_PATH="${pkgs.qt6.qtbase}/${pkgs.qt6.qtbase.qtPluginPrefix}:${pkgs.qt6.qtwayland}/${pkgs.qt6.qtbase.qtPluginPrefix}"
              export QT_QPA_PLATFORM_PLUGIN_PATH="${pkgs.qt6.qtbase}/${pkgs.qt6.qtbase.qtPluginPrefix}/platforms"
              export QT_QPA_PLATFORM="wayland;xcb"
            '';
          };
        });
    };
}
