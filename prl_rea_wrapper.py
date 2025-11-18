import os
import sys
import json
import logging
import argparse
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import time
import traceback

# Agregar path para imports locales
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import requests
    from bs4 import BeautifulSoup
    from pyairtable import Api
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
except ImportError as e:
    print(f"Error de importación: {e}")
    print("Instala las dependencias con: pip install -r requirements.txt")
    sys.exit(1)


class PRLReaWrapper:
    """
    Wrapper para automatización REA con selección por timestamp
    Diseñado para ejecución programada cada 2 horas
    """
    
    def __init__(self, config_path: str = "config.json", debug: bool = False):
        """Inicializar wrapper con configuración"""
        
        # Obtener directorio donde está el script/ejecutable
        if getattr(sys, 'frozen', False):
            # Si es ejecutable empaquetado
            self.base_dir = os.path.dirname(sys.executable)
        else:
            # Si es script Python
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Configurar logging (siempre en directorio del ejecutable)
        self.setup_logging(debug)
        
        # Cargar configuración (siempre desde directorio del ejecutable)
        config_full_path = os.path.join(self.base_dir, config_path)
        self.config = self.load_config(config_full_path)
        
        # Inicializar variables
        self.session = None
        self.airtable = None
        self.table = None
        
        # Estadísticas de ejecución
        self.stats = {
            'procesados': 0,
            'exitosos': 0,
            'errores': 0,
            'no_encontrados': 0,
            'inicio': datetime.now(),
            'fin': None
        }
        
        self.logger.info("🚀 PRLReaWrapper iniciado")
        
    def setup_logging(self, debug: bool):
        """Configurar sistema de logging en directorio del ejecutable"""
        
        # Crear directorio de logs en la misma carpeta del ejecutable
        logs_dir = os.path.join(self.base_dir, "logs")
        os.makedirs(logs_dir, exist_ok=True)
        
        # Nivel de logging
        level = logging.DEBUG if debug else logging.INFO
        
        # Formato
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Logger principal
        self.logger = logging.getLogger('PRL_REA_WRAPPER')
        self.logger.setLevel(level)
        
        # Limpiar handlers existentes
        self.logger.handlers = []
        
        # Handler para archivo (en directorio del ejecutable)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = os.path.join(logs_dir, f"prl_rea_{timestamp}.log")
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Handler para consola
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        self.logger.info(f"📁 Log guardado en: {log_file}")
        self.logger.info(f"📂 Directorio base: {self.base_dir}")
        
    def load_config(self, config_path: str) -> Dict:
        """Cargar configuración desde archivo JSON con validación de seguridad"""
        
        try:
            if not os.path.exists(config_path):
                self.create_default_config(config_path)
                self.logger.error("🔐 CONFIGURACIÓN REQUERIDA")
                self.logger.error("=" * 50)
                self.logger.error("Por seguridad, las credenciales deben estar en config.json")
                self.logger.error(f"Edita el archivo: {config_path}")
                self.logger.error("Reemplaza 'TU_TOKEN_AQUI' con tu token real")
                self.logger.error("=" * 50)
                raise SystemExit("Configuración incompleta. Edita config.json con tus credenciales.")
                
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                
            # Validar configuración de seguridad
            required_keys = ['airtable_token', 'base_id', 'table_name']
            for key in required_keys:
                if key not in config:
                    raise ValueError(f"Falta clave requerida en config.json: {key}")
                if config[key] in ['', 'TU_TOKEN_AQUI', 'TU_BASE_ID_AQUI']:
                    raise ValueError(f"Debes configurar {key} en config.json")
                    
            # Validar que el token parece real
            if not config['airtable_token'].startswith('pat'):
                self.logger.warning("⚠️ El token no parece ser un Personal Access Token válido")
                
            self.logger.info("✅ Configuración cargada y validada")
            self.logger.info(f"🔗 Base: {config['base_id']}")
            self.logger.info(f"📋 Tabla: {config['table_name']}")
            return config
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando configuración: {e}")
            raise
            
    def create_default_config(self, config_path: str):
        """Crear archivo de configuración por defecto"""
        
        default_config = {
            "airtable_token": "TU_TOKEN_AQUI",
            "base_id": "TU_BASE_ID_AQUI",
            "table_name": "CI_SUBCONTRATAS",
            "view_name": "ReaAutomaticoList",
            "batch_size": 15,
            "delay_between_requests": 2,
            "max_retries": 3,
            "timeout": 30,
            "rea_url": "https://expinterweb.mites.gob.es/rea/pub/consulta.htm"
        }
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, indent=2, ensure_ascii=False)
            
        print(f"⚠️  Archivo de configuración creado: {config_path}")
        print("📝 Por favor edita el archivo con tus credenciales y ejecuta de nuevo")
        sys.exit(0)
        
    def setup_session(self):
        """Configurar sesión HTTP con reintentos"""
        
        self.session = requests.Session()
        
        # Configurar reintentos
        retry_strategy = Retry(
            total=self.config.get('max_retries', 3),
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Headers
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        # Deshabilitar verificación SSL
        self.session.verify = False
        
        self.logger.debug("🔧 Sesión HTTP configurada")
        
    def setup_airtable(self):
        """Configurar conexión a Airtable"""
        
        try:
            self.airtable = Api(self.config['airtable_token'])
            self.table = self.airtable.table(
                self.config['base_id'], 
                self.config['table_name']
            )
            
            # Test de conexión
            self.table.first()
            
            self.logger.info("✅ Conexión a Airtable establecida")
            
        except Exception as e:
            self.logger.error(f"❌ Error conectando a Airtable: {e}")
            raise
            
    def get_companies_to_process(self) -> List[Dict]:
        """
        Obtener empresas para procesar, priorizando por timestamp más antiguo
        Procesa TODOS los registros válidos, priorizando los más antiguos
        """
        
        try:
            # Obtener TODOS los registros válidos que procedan para verificación REA
            # Añadido filtro para empresas ACTIVAS únicamente
            formula = "AND({SUBCONTRATA} != '', {CIF} != '', {PROCEDE_REA_AUTO} = 'SI_PROCEDE', {EMPRESA_ACTIVA/INACTIVA} = 'ACTIVA')"
            
            records = self.table.all(
                formula=formula,
                sort=['REA_COMPROBACION_AUT']  # Ordenar por timestamp (más antiguo primero)
            )
            
            # Limitar a batch_size
            batch_size = self.config.get('batch_size', 15)
            
            # Separar registros sin verificar vs ya verificados
            unverified = []
            verified = []
            
            for record in records:
                fields = record.get('fields', {})
                last_check = fields.get('REA_COMPROBACION_AUT')
                
                if not last_check or last_check.strip() == '':
                    unverified.append(record)
                else:
                    verified.append(record)
            
            # Priorizar: primero sin verificar, luego los más antiguos
            selected = unverified[:batch_size]
            
            # Si no hay suficientes sin verificar, completar con verificados antiguos
            if len(selected) < batch_size:
                remaining = batch_size - len(selected)
                selected.extend(verified[:remaining])
            
            self.logger.info(f"📋 Total registros válidos (ACTIVAS + SI_PROCEDE): {len(records)}")
            self.logger.info(f"🆕 Sin verificar: {len(unverified)}")
            self.logger.info(f"✅ Ya verificados: {len(verified)}")
            self.logger.info(f"🎯 Seleccionados para procesar: {len(selected)}")
            
            return selected
            
        except Exception as e:
            self.logger.error(f"❌ Error obteniendo empresas: {e}")
            raise
            
    def detect_document_type(self, cif_nif: str, tipo_empresa: str = None) -> str:
        """Detectar tipo de documento usando la misma lógica que el script original"""
        
        # Si tenemos el tipo desde Airtable, usarlo
        if tipo_empresa:
            tipo_map = {
                'NIF': '1',
                'CIF': '3', 
                'NIE': '2',
                'PASAPORTE': '6'
            }
            if tipo_empresa.upper() in tipo_map:
                return tipo_map[tipo_empresa.upper()]
        
        # Detección automática (igual que rea_consultor.py)
        cif_nif = cif_nif.upper().strip()
        
        if re.match(r'^[0-9]{8}[A-Z]$', cif_nif):
            return '1'  # NIF
        elif re.match(r'^[ABCDEFGHJNPQRSUVW][0-9]{7}[0-9A-J]$', cif_nif):
            return '3'  # CIF
        elif re.match(r'^[XYZ][0-9]{7}[A-Z]$', cif_nif):
            return '2'  # NIE
        else:
            return '3'  # Por defecto CIF
        
    def consultar_rea(self, cif_nif: str, empresa: str, tipo_empresa: str = None) -> Tuple[str, str]:
        """
        Consultar REA usando exactamente la misma lógica que rea_consultor.py
        """
        
        try:
            # Detectar tipo de documento (usar campo TIPO_ID_EMPRESA si está disponible)
            tipo_codigo = self.detect_document_type(cif_nif, tipo_empresa)
            
            self.logger.debug(f"🔍 Consultando {tipo_codigo}: {cif_nif} - {empresa}")
            
            # Headers para POST (iguales que rea_consultor.py)
            self.session.headers.update({
                'Content-Type': 'application/x-www-form-urlencoded',
                'Origin': 'https://expinterweb.mites.gob.es',
                'Referer': 'https://expinterweb.mites.gob.es/rea/pub/consulta.htm',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'same-origin',
            })
            
            # Datos del formulario (exactamente igual que rea_consultor.py)
            form_data = {
                'tipoIdentificacion': tipo_codigo,
                'numIdentificacion': cif_nif.upper().strip(),
                'submitButton_mostrar': 'Mostrar'
            }
            
            # Realizar consulta POST directamente
            response = self.session.post(
                self.config['rea_url'],
                data=form_data,
                timeout=self.config.get('timeout', 30),
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Parsear respuesta (igual que rea_consultor.py)
            soup = BeautifulSoup(response.content, 'html.parser')
            texto = soup.get_text()
            
            # Buscar el identificador en la respuesta
            if cif_nif in texto:
                # Buscar tabla de resultados
                tabla_consulta = soup.find('table', id='tabla-consulta')
                if tabla_consulta:
                    return "REGISTRO ES CORRECTO", "Empresa encontrada en tabla REA"
                
                # Buscar otros indicadores de éxito
                if 'inscrita' in texto.lower() or 'acreditada' in texto.lower():
                    return "REGISTRO ES CORRECTO", "Empresa encontrada en REA"
                    
                # Si está el identificador pero no hay tabla, puede ser error de formato
                return "REGISTRO ES CORRECTO", "Empresa encontrada en REA"
            else:
                # Buscar mensajes de error específicos
                if "no existe ningún registro" in texto.lower():
                    return "NO ENCONTRADO", "Empresa no registrada en REA"
                elif "error" in texto.lower():
                    return "ERROR", "Error en consulta REA"
                else:
                    return "NO ENCONTRADO", "Empresa no encontrada en REA"
                    
        except requests.RequestException as e:
            self.logger.error(f"❌ Error de conexión REA: {e}")
            return "ERROR_CONEXION", str(e)
        except Exception as e:
            self.logger.error(f"❌ Error consultando REA: {e}")
            return "ERROR", str(e)
            
    def update_record(self, record_id: str, resultado: str, detalle: str):
        """Actualizar registro en Airtable"""
        
        try:
            update_data = {
                'REA_RESULT': resultado,
                'REA_COMPROBACION_AUT': datetime.now().isoformat()
            }
            
            self.table.update(record_id, update_data)
            self.logger.debug(f"✅ Registro {record_id} actualizado")
            
        except Exception as e:
            self.logger.error(f"❌ Error actualizando registro {record_id}: {e}")
            
    def process_companies(self, companies: List[Dict]) -> Dict:
        """Procesar lista de empresas"""
        
        results = {
            'procesados': 0,
            'exitosos': 0,
            'errores': 0,
            'no_encontrados': 0
        }
        
        delay = self.config.get('delay_between_requests', 2)
        
        for i, record in enumerate(companies, 1):
            try:
                fields = record['fields']
                record_id = record['id']
                empresa = fields.get('SUBCONTRATA', 'N/A')
                cif_nif = fields.get('CIF', '')
                tipo_empresa = fields.get('TIPO_ID_EMPRESA', '')
                
                self.logger.info(f"📊 Procesando {i}/{len(companies)}: {empresa}")
                
                # Consultar REA
                resultado, detalle = self.consultar_rea(cif_nif, empresa, tipo_empresa)
                
                # Actualizar registro
                self.update_record(record_id, resultado, detalle)
                
                # Actualizar estadísticas
                results['procesados'] += 1
                
                if resultado == "REGISTRO ES CORRECTO":
                    results['exitosos'] += 1
                    self.logger.info(f"✅ {empresa}: REGISTRO ES CORRECTO")
                elif resultado == "NO ENCONTRADO":
                    results['no_encontrados'] += 1
                    self.logger.warning(f"⚠️  {empresa}: NO ENCONTRADO")
                else:
                    results['errores'] += 1
                    self.logger.error(f"❌ {empresa}: {resultado}")
                    
                # Pausa entre requests (excepto el último)
                if i < len(companies):
                    self.logger.debug(f"⏳ Pausando {delay} segundos...")
                    time.sleep(delay)
                    
            except Exception as e:
                results['errores'] += 1
                self.logger.error(f"❌ Error procesando empresa {i}: {e}")
                
        return results
        
    def run(self) -> bool:
        """Ejecutar proceso completo"""
        
        try:
            self.logger.info("🏁 Iniciando proceso REA")
            
            # Setup
            self.setup_session()
            self.setup_airtable()
            
            # Obtener empresas
            companies = self.get_companies_to_process()
            
            if not companies:
                self.logger.info("✅ No hay empresas pendientes de procesar")
                return True
                
            # Procesar empresas
            results = self.process_companies(companies)
            
            # Actualizar estadísticas
            self.stats.update(results)
            self.stats['fin'] = datetime.now()
            
            # Log final
            duration = self.stats['fin'] - self.stats['inicio']
            self.logger.info("=" * 50)
            self.logger.info("📈 RESUMEN DE EJECUCIÓN")
            self.logger.info("=" * 50)
            self.logger.info(f"⏱️  Duración: {duration}")
            self.logger.info(f"📊 Procesados: {self.stats['procesados']}")
            self.logger.info(f"✅ Exitosos: {self.stats['exitosos']}")
            self.logger.info(f"⚠️  No encontrados: {self.stats['no_encontrados']}")
            self.logger.info(f"❌ Errores: {self.stats['errores']}")
            self.logger.info("=" * 50)
            
            return True
            
        except Exception as e:
            self.logger.error(f"💥 Error crítico: {e}")
            self.logger.error(traceback.format_exc())
            return False
        finally:
            if self.session:
                self.session.close()


def main():
    """Función principal"""
    
    parser = argparse.ArgumentParser(description='PRL REA Wrapper - Automatización REA')
    parser.add_argument('--debug', action='store_true', help='Habilitar logging detallado')
    parser.add_argument('--config', default='config.json', help='Archivo de configuración')
    
    args = parser.parse_args()
    
    # Crear wrapper
    wrapper = PRLReaWrapper(config_path=args.config, debug=args.debug)
    
    # Ejecutar
    success = wrapper.run()
    
    # Código de salida
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()