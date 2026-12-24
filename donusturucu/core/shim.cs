global using Half = SharpDX.Half;
namespace SharpDX { public static class Utilities { public static int SizeOf<T>() where T:struct => System.Runtime.CompilerServices.Unsafe.SizeOf<T>(); } }
