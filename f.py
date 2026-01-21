from werkzeug.security import generate_password_hash

def generar_hash(contrasena: str) -> str:
    return generate_password_hash(
        contrasena,
        method="pbkdf2:sha256:1000000"
    )

if __name__ == "__main__":
    pwd = input("Escribe la contraseña: ")
    hash_generado = generar_hash(pwd)
    print("\nHash generado:\n")
    print(hash_generado)
